window.onload = displayHistory;
async function performScan() {
    const urlInput = document.getElementById('urlInput').value.trim();
    const resultArea = document.getElementById('resultArea');
    const verdictText = document.getElementById('verdictText');
    const flagList = document.getElementById('flagList');

    if (!urlInput) return;

    // Reset and show loading
    resultArea.classList.remove('hidden');
    verdictText.innerText = "🔍 Analyzing Structural Patterns...";
    verdictText.className = "scanning";
    flagList.innerHTML = "";

    try {
        const response = await fetch('/scan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: urlInput })
        });

        const data = await response.json();

        saveToHistory(urlInput, data.verdict, data.color);
        displayHistory();
        // Final result display
        verdictText.innerText = `Verdict: ${data.verdict}`;
        verdictText.className = data.color; // red, orange, or green


        if (data.flags.length > 0) {
            data.flags.forEach(flag => {
                let li = document.createElement('li');
                li.innerText = `⚠️ ${flag}`;
                flagList.appendChild(li);
            });
        } else {
            flagList.innerHTML = "<li>✅ No obvious structural risks found.</li>";
        }

    } catch (error) {
        verdictText.innerText = "❌ Connection Error";
        verdictText.className = "red";
    }
}
function saveToHistory(url, verdict, color) {
    let history = JSON.parse(localStorage.getItem('scanHistory')) || [];
    
    // Add new scan to the start of the array
    history.unshift({ url, verdict, color, date: new Date().toLocaleTimeString() });

    // Keep only the last 5-10 scans
    if (history.length > 10) history.pop();

    localStorage.setItem('scanHistory', JSON.stringify(history));
}

function displayHistory() {
    const historyList = document.getElementById('historyList');
    const history = JSON.parse(localStorage.getItem('scanHistory')) || [];

    historyList.innerHTML = history.map(item => `
        <li>
            <span class="history-url">${item.url}</span>
            <span class="history-verdict ${item.color}">${item.verdict}</span>
            <span class="history-time">${item.date}</span>
        </li>
    `).join('');
}

function clearHistory() {
    localStorage.removeItem('scanHistory');
    displayHistory();
}