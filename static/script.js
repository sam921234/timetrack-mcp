
// Get references to HTML elements

const timeEntryForm = document.getElementById("timeEntryForm");
const entriesTableBody = document.getElementById("entriesTableBody");
const formMessage = document.getElementById("formMessage");
const projectSummary = document.getElementById("projectSummary");


// Function 1: Fetch and display all time entries

async function loadEntries() {

    try {

        const response = await fetch("/api/entries");

        if (!response.ok) {
            throw new Error("Failed to load entries");
        }

        const entries = await response.json();

        entriesTableBody.innerHTML = "";

        if (entries.length === 0) {
            entriesTableBody.innerHTML = `
                <tr>
                    <td colspan="5">No time entries found.</td>
                </tr>
            `;
            return;
        }

        entries.forEach(entry => {

            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${entry.employee_name}</td>
                <td>${entry.project}</td>
                <td>${entry.entry_date}</td>
                <td>${entry.hours}</td>
                <td>${entry.description}</td>
            `;

            entriesTableBody.appendChild(row);

        });

    } catch (error) {

        entriesTableBody.innerHTML = `
            <tr>
                <td colspan="5">Unable to load entries.</td>
            </tr>
        `;

        console.error(error);

    }

}


// Function 2: Submit a new time entry

timeEntryForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const entry = {

        employee_name: document.getElementById("employee_name").value,
        project: document.getElementById("project").value,
        entry_date: document.getElementById("entry_date").value,
        hours: parseFloat(document.getElementById("hours").value),
        description: document.getElementById("description").value

    };

    try {

        const response = await fetch("/api/entries", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(entry)

        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || "Failed to save entry");
        }

        const result = await response.json();

        formMessage.textContent = "Time entry saved successfully!";
        formMessage.style.color = "green";

        timeEntryForm.reset();

        await loadEntries();
        await loadProjectSummary();

    } catch (error) {

        formMessage.textContent = error.message;
        formMessage.style.color = "red";

        console.error(error);

    }

});


// Function 3: Fetch and display project summaries

async function loadProjectSummary() {

    try {

        const entriesResponse = await fetch("/api/entries");

        if (!entriesResponse.ok) {
            throw new Error("Failed to load project data");
        }

        const entries = await entriesResponse.json();

        const summary = {};

        entries.forEach(entry => {

            if (!summary[entry.project]) {
                summary[entry.project] = 0;
            }

            summary[entry.project] += entry.hours;

        });

        projectSummary.innerHTML = "";

        if (Object.keys(summary).length === 0) {
            projectSummary.textContent = "No project data available.";
            return;
        }

        Object.entries(summary).forEach(([project, hours]) => {

            const item = document.createElement("p");

            item.textContent = `${project}: ${hours.toFixed(1)} hours`;

            projectSummary.appendChild(item);

        });

    } catch (error) {

        projectSummary.textContent = "Unable to load project summary.";

        console.error(error);

    }

}


// Load data when the webpage opens

document.addEventListener("DOMContentLoaded", function() {

    loadEntries();

    loadProjectSummary();

});
