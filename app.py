from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from scapy.all import ARP, Ether, srp
import socket
from typing import Dict, List
from datetime import datetime

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class NetworkConfig(BaseModel):
    network: str 

class Device:
    def __init__(self, ip: str, mac: str, hostname: str):
        self.ip = ip
        self.mac = mac
        self.hostname = hostname
        self.status = "active"  
        self.last_seen = datetime.now()
        self.missed_scans = 0

# almacenar dispositivos conectadodos
devices_db: Dict[str, Device] = {}

def get_hostname(ip: str) -> str:
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        return hostname
    except:
        return "desconocido"

def scan_network(network: str) -> List[Dict]:
    """
    Escanea la red usando ARP requests
    network: formato CIDR (ej: 192.168.1.0/24)
    """
    try:
        # Crear paquete ARP
        arp = ARP(pdst=network)
        ether = Ether(dst="ff:ff:ff:ff:ff:ff")
        packet = ether/arp
        
        # Enviar paquete y recibir respuestas y un limite de tiempo
        result = srp(packet, timeout=3, verbose=0)[0]
        
        devices = []
        for sent, received in result:
            ip = received.psrc
            mac = received.hwsrc
            hostname = get_hostname(ip)
            devices.append({
                'ip': ip,
                'mac': mac,
                'hostname': hostname
            })
        
        return devices
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al escanear: {str(e)}")

@app.post("/scan")
async def perform_scan(config: NetworkConfig):
    """
    Realiza un escaneo de la red y actualiza el estado de los dispositivos
    """
    # Escanear la red
    detected_devices = scan_network(config.network)
    detected_ips = set()
    
    # Actualizar o agregar dispositivos activos
    for device_data in detected_devices:
        ip = device_data['ip']
        detected_ips.add(ip)
        
        if ip in devices_db:
            # Dispositivo ya conocido - reactivar
            devices_db[ip].status = "active"
            devices_db[ip].last_seen = datetime.now()
            devices_db[ip].missed_scans = 0
            # Actualizar MAC y hostname por si cambiaron
            devices_db[ip].mac = device_data['mac']
            devices_db[ip].hostname = device_data['hostname']
        else:
            # Nuevo dispositivo
            devices_db[ip] = Device(
                ip=ip,
                mac=device_data['mac'],
                hostname=device_data['hostname']
            )
    
    # Actualizar dispositivos que no respondieron
    devices_to_remove = []
    for ip, device in devices_db.items():
        if ip not in detected_ips:
            device.missed_scans += 1
            
            if device.missed_scans == 1:
                # Primera vez que no responde - marcar como inactivo
                device.status = "inactive"
            elif device.missed_scans >= 2:
                # Segunda vez que no responde - marcar para eliminar
                devices_to_remove.append(ip)
    
    # Eliminar dispositivos que no han respondido en 2 escaneos
    for ip in devices_to_remove:
        del devices_db[ip]
    
    # Preparar respuesta
    result = []
    for ip, device in devices_db.items():
        result.append({
            'ip': device.ip,
            'mac': device.mac,
            'hostname': device.hostname,
            'status': device.status,
            'last_seen': device.last_seen.isoformat(),
            'missed_scans': device.missed_scans
        })
    
    return {
        'total_devices': len(result),
        'active': len([d for d in result if d['status'] == 'active']),
        'inactive': len([d for d in result if d['status'] == 'inactive']),
        'devices': sorted(result, key=lambda x: x['ip'])
    }

@app.get("/devices")
async def get_devices():
    """Obtiene la lista actual de dispositivos sin realizar escaneo"""
    result = []
    for ip, device in devices_db.items():
        result.append({
            'ip': device.ip,
            'mac': device.mac,
            'hostname': device.hostname,
            'status': device.status,
            'last_seen': device.last_seen.isoformat(),
            'missed_scans': device.missed_scans
        })
    
    return {
        'total_devices': len(result),
        'active': len([d for d in result if d['status'] == 'active']),
        'inactive': len([d for d in result if d['status'] == 'inactive']),
        'devices': sorted(result, key=lambda x: x['ip'])
    }

@app.delete("/devices")
async def clear_devices():
    devices_db.clear()
    return {"message": "Dispositivos eliminados"}

@app.get("/")
async def root():
    return {"message": "Network Scanner API - use /docs for documentation"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)