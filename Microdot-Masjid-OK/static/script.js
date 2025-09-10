// Fetch API DataMasjid
async function fetchDataMasjid() {
    try {
        const response = await fetch('http://192.168.57.2:5000/api/masjid');
        if (!response.ok) throw new Error('Failed to fetch data masjid');

        const data = await response.json();
        
        const formatRupiahKas = data.totalkas.toLocaleString("id-ID", {
        style: "currency", currency: "IDR",});
        
        const formatRupiahPengeluaran = data.pengeluaran.toLocaleString("id-ID", {
        style: "currency", currency: "IDR",});
        
        document.getElementById('totalkas').innerText = formatRupiahKas;
        document.getElementById('pengeluaran').innerText = formatRupiahPengeluaran;
        document.getElementById('takmir').innerText = data.takmir;
    } catch (error) {
        console.error('Error fetching data:', error);
    }
}


// Fetch API Data
async function fetchData() {
    try {
        const response = await fetch('/api/data');
        if (!response.ok) throw new Error('Failed to fetch data');

        const data = await response.json();
        document.getElementById('temperature').innerText = data.temperature;
        document.getElementById('ldr').innerText = data.ldr;
    } catch (error) {
        console.error('Error fetching data:', error);
    }
}

// Fetch API Data status lampu
async function fetchDataLampu() {
  try {
    const response = await fetch('/api/light-status');
    if (!response.ok) throw new Error('Failed to fetch data status lampu');

    const data = await response.json();

    updateLightStatus(1, data.dataLed1 === 1);
    updateLightStatus(2, data.dataLed2 === 1);
    updateLightStatus(3, data.dataLed3 === 1);
    
    if(data.dataLed1 == 1){
    document.getElementById('toggle-lampu1').innerText = 'Matikan'
    }else{
    document.getElementById('toggle-lampu1').innerText = 'Nyalakan'
    }
    
    if(data.dataLed2 == 1){
    document.getElementById('toggle-lampu2').innerText = 'Matikan'
    }else{
    document.getElementById('toggle-lampu2').innerText = 'Nyalakan'
    }
    
    if(data.dataLed3 == 1){
    document.getElementById('toggle-lampu3').innerText = 'Matikan'
    }else{
    document.getElementById('toggle-lampu3').innerText = 'Nyalakan'
    }
    
  } catch (error) {
    console.error('Error fetching data:', error);
  }
}


// Update data setiap 1 detik
setInterval(fetchAll, 500)

async function fetchAll() {
  await fetchData();
  await fetchDataMasjid();
  await fetchDataLampu();
}

fetchAll()