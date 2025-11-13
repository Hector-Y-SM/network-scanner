        const API_URL = 'http://localhost:8000';
        let scanning = false;

        function showAlert(message, type = 'info') {
            const alertContainer = document.getElementById('alertContainer');
            const alertClass = type === 'error' ? 'alert-error' : 'alert-info';
            alertContainer.innerHTML = `<div class="alert ${alertClass}">${message}</div>`;
            
            setTimeout(() => {
                alertContainer.innerHTML = '';
            }, 5000);
        }

        async function scanNetwork() {
            if (scanning) return;

            const networkInput = document.getElementById('networkInput').value.trim();
            
            if (!networkInput) {
                showAlert('Por favor ingresa una red válida (ej: 192.168.1.0/24)', 'error');
                return;
            }

            scanning = true;
            const scanBtn = document.getElementById('scanBtn');
            scanBtn.disabled = true;
            scanBtn.innerHTML = '⏳ Escaneando...';

            const devicesContainer = document.getElementById('devicesContainer');
            devicesContainer.innerHTML = '<div class="loading"><div class="spinner"></div><p>Escaneando la red...</p></div>';

            try {
                const response = await fetch(`${API_URL}/scan`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ network: networkInput })
                });

                if (!response.ok) {
                    throw new Error('Error al escanear la red');
                }

                const data = await response.json();
                displayDevices(data);
                showAlert(`Escaneo completado: ${data.active} activos, ${data.inactive} inactivos`);
            } catch (error) {
                showAlert(`Error: ${error.message}. Asegúrate de que el backend esté ejecutándose.`, 'error');
                devicesContainer.innerHTML = '<div class="empty-state"><h2>Error al conectar con el servidor</h2><p>Verifica que el backend esté ejecutándose en el puerto 8000</p></div>';
            } finally {
                scanning = false;
                scanBtn.disabled = false;
                scanBtn.innerHTML = '🔍 Escanear Red';
            }
        }

        function displayDevices(data) {
            const devicesContainer = document.getElementById('devicesContainer');
            document.getElementById('totalDevices').textContent = data.total_devices;
            document.getElementById('activeDevices').textContent = data.active;
            document.getElementById('inactiveDevices').textContent = data.inactive;

            if (data.devices.length === 0) {
                devicesContainer.innerHTML = '<div class="empty-state"><h2>No hay dispositivos detectados</h2><p>Verifica la configuración de red e intenta nuevamente</p></div>';
                return;
            }

            const devicesHTML = data.devices.map(device => `
                <div class="device-card ${device.status}">
                    <span class="device-status ${device.status}">
                        ${device.status === 'active' ? '🟢 Activo' : '⚫ Inactivo'}
                    </span>
                    <div class="device-info">
                        <div>
                            <label>IP:</label>
                            <span>${device.ip}</span>
                        </div>
                        <div>
                            <label>MAC:</label>
                            <span>${device.mac}</span>
                        </div>
                        <div>
                            <label>Hostname:</label>
                            <span>${device.hostname}</span>
                        </div>

                    </div>
                </div>
            `).join('');

            devicesContainer.innerHTML = `<div class="device-grid">${devicesHTML}</div>`;
        }
/**
 *  <div>
 *      <label>Último visto:</label>
 *      <span>${new Date(device.last_seen).toLocaleString('es-MX')}</span>
 *   </div>
 */
    async function clearDevices() {
        if (!confirm('¿Estás seguro de que quieres limpiar todos los dispositivos?')) {
            return;
        }
        try {
            await fetch(`${API_URL}/devices`, {
                method: 'DELETE'
            });
            document.getElementById('totalDevices').textContent = '0';
            document.getElementById('activeDevices').textContent = '0';
            document.getElementById('inactiveDevices').textContent = '0';
            
            const devicesContainer = document.getElementById('devicesContainer');
            devicesContainer.innerHTML = '<div class="empty-state"><h2>Dispositivos eliminados</h2><p>Inicia un nuevo escaneo para descubrir dispositivos</p></div>';
            
            showAlert('Todos los dispositivos han sido eliminados');
        } catch (error) {
            showAlert('Error al limpiar dispositivos', 'error');
        }
    }
    
    document.getElementById('networkInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            scanNetwork();
        }
    });