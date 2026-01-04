/** @format */

// Tab switching
function showTab(tabName) {
  // Hide all tabs
  document.querySelectorAll('.tab-content').forEach((tab) => {
    tab.classList.remove('active');
  });

  // Remove active class from all buttons
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.classList.remove('active');
  });

  // Show selected tab
  document.getElementById(tabName).classList.add('active');

  // Add active class to clicked button
  event.target.classList.add('active');

  // Load records if records tab is clicked
  if (tabName === 'records') {
    loadRecords();
  }
}

// Calculate Rent
document
  .getElementById('calculateForm')
  .addEventListener('submit', async (e) => {
    e.preventDefault();

    const data = {
      base_rent: document.getElementById('base_rent').value || 0,
      utilities: document.getElementById('utilities').value || 0,
      maintenance: document.getElementById('maintenance').value || 0,
      parking: document.getElementById('parking').value || 0,
      late_fee: document.getElementById('late_fee').value || 0,
    };

    try {
      const response = await fetch('/calculate-rent', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });

      const result = await response.json();

      if (response.ok) {
        displayCalculateResult(result);
      } else {
        showError('calculateResult', result.error);
      }
    } catch (error) {
      showError('calculateResult', 'Failed to calculate rent');
    }
  });

function displayCalculateResult(data) {
  const resultDiv = document.getElementById('calculateResult');
  resultDiv.innerHTML = `
        <div class="result-card">
            <h3>Rent Breakdown</h3>
            <div class="result-item">
                <span>Base Rent:</span>
                <span>PKR ${data.base_rent.toLocaleString()}</span>
            </div>
            <div class="result-item">
                <span>Utilities:</span>
                <span>PKR ${data.utilities.toLocaleString()}</span>
            </div>
            <div class="result-item">
                <span>Maintenance:</span>
                <span>PKR ${data.maintenance.toLocaleString()}</span>
            </div>
            <div class="result-item">
                <span>Parking:</span>
                <span>PKR ${data.parking.toLocaleString()}</span>
            </div>
            <div class="result-item">
                <span>Late Fee:</span>
                <span>PKR ${data.late_fee.toLocaleString()}</span>
            </div>
            <div class="result-item">
                <span>Total Rent:</span>
                <span>PKR ${data.total_rent.toLocaleString()}</span>
            </div>
        </div>
    `;
}

// Split Rent
document.getElementById('splitForm').addEventListener('submit', async (e) => {
  e.preventDefault();

  const data = {
    total_rent: document.getElementById('split_total').value,
    roommates: document.getElementById('roommates').value,
  };

  try {
    const response = await fetch('/split-rent', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    const result = await response.json();

    if (response.ok) {
      displaySplitResult(result);
    } else {
      showError('splitResult', result.error);
    }
  } catch (error) {
    showError('splitResult', 'Failed to split rent');
  }
});

function displaySplitResult(data) {
  const resultDiv = document.getElementById('splitResult');
  let html = `
        <div class="result-card">
            <h3>Rent Split (Total: PKR ${data.total_rent.toLocaleString()})</h3>
    `;

  for (const [person, amount] of Object.entries(data.split_details)) {
    html += `
            <div class="result-item">
                <span>${person}:</span>
                <span>PKR ${amount.toLocaleString()}</span>
            </div>
        `;
  }

  html += `</div>`;
  resultDiv.innerHTML = html;
}

// Add Record
document.getElementById('recordForm').addEventListener('submit', async (e) => {
  e.preventDefault();

  const data = {
    tenant_name: document.getElementById('tenant_name').value,
    month: document.getElementById('month').value,
    year: document.getElementById('year').value,
    amount_paid: document.getElementById('amount_paid').value,
    payment_date: document.getElementById('payment_date').value || 'N/A',
  };

  try {
    const response = await fetch('/rent-record', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    const result = await response.json();

    if (response.ok) {
      showSuccess('recordResult', result.message);
      document.getElementById('recordForm').reset();
    } else {
      showError('recordResult', result.error);
    }
  } catch (error) {
    showError('recordResult', 'Failed to add record');
  }
});

// Load Records
async function loadRecords() {
  try {
    const response = await fetch('/rent-records');
    const result = await response.json();

    displayRecords(result.records);
  } catch (error) {
    showError('recordsList', 'Failed to load records');
  }
}

function displayRecords(records) {
  const listDiv = document.getElementById('recordsList');

  if (records.length === 0) {
    listDiv.innerHTML =
      '<p style="text-align: center; color: #999; padding: 20px;">No records found</p>';
    return;
  }

  let html = '';
  records.forEach((record) => {
    html += `
            <div class="record-card">
                <h4>${record.tenant_name} - ${record.month} ${record.year}</h4>
                <p><strong>Amount Paid:</strong> PKR ${record.amount_paid.toLocaleString()}</p>
                <p><strong>Payment Date:</strong> ${record.payment_date}</p>
                <p><strong>Record ID:</strong> #${record.id}</p>
            </div>
        `;
  });

  listDiv.innerHTML = html;
}

// Annual Summary
document.getElementById('annualForm').addEventListener('submit', async (e) => {
  e.preventDefault();

  const data = {
    monthly_rent: document.getElementById('monthly_rent').value,
    months_paid: document.getElementById('months_paid').value,
  };

  try {
    const response = await fetch('/annual-summary', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    const result = await response.json();

    if (response.ok) {
      displayAnnualResult(result);
    } else {
      showError('annualResult', result.error);
    }
  } catch (error) {
    showError('annualResult', 'Failed to calculate summary');
  }
});

function displayAnnualResult(data) {
  const resultDiv = document.getElementById('annualResult');
  resultDiv.innerHTML = `
        <div class="result-card">
            <h3>Annual Summary</h3>
            <div class="result-item">
                <span>Monthly Rent:</span>
                <span>PKR ${data.monthly_rent.toLocaleString()}</span>
            </div>
            <div class="result-item">
                <span>Months Paid:</span>
                <span>${data.months_paid} months</span>
            </div>
            <div class="result-item">
                <span>Total Annual Rent:</span>
                <span>PKR ${data.total_annual_rent.toLocaleString()}</span>
            </div>
            <div class="result-item">
                <span>Average Monthly:</span>
                <span>PKR ${data.average_monthly.toLocaleString()}</span>
            </div>
        </div>
    `;
}

// Helper functions
function showError(elementId, message) {
  document.getElementById(elementId).innerHTML = `
        <div class="error">${message}</div>
    `;
}

function showSuccess(elementId, message) {
  document.getElementById(elementId).innerHTML = `
        <div class="success">${message}</div>
    `;
}
