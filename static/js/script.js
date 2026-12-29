
const analyzeBtn = document.getElementById("analyzeBtn");
const projectRequest = document.getElementById("projectRequest");
const message = document.getElementById("message");
const results = document.getElementById("results");


function displayList(elementId, items, getText) {

    const list = document.getElementById(elementId);

    list.innerHTML = "";

    if (items.length === 0) {
        const li = document.createElement("li");
        li.textContent = "No items identified.";
        list.appendChild(li);
        return;
    }

    items.forEach(item => {

        const li = document.createElement("li");

        li.textContent = getText(item);

        list.appendChild(li);

    });
}


analyzeBtn.addEventListener("click", async function () {

    const request = projectRequest.value.trim();

    if (request.length < 20) {

        message.style.color = "#dc2626";
        message.textContent =
            "Please enter at least 20 characters.";

        return;
    }

    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing...";

    results.style.display = "none";

    message.style.color = "#64748b";
    message.textContent = "Processing your request...";

    try {

        const response = await fetch("/api/analyze", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                project_request: request
            })

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "Something went wrong."
            );
        }

        const analysis = result.analysis;

        displayList(
            "confirmedList",
            analysis.confirmed,
            item => item.requirement
        );

        displayList(
            "unclearList",
            analysis.unclear,
            item => item.requirement + " — " + item.reason
        );

        displayList(
            "missingList",
            analysis.missing,
            item => item.field + " — " + item.status
        );

        displayList(
            "checklistList",
            analysis.checklist,
            item => item.task
        );

        displayList(
            "questionsList",
            analysis.questions,
            question => question
        );

        results.style.display = "block";

        message.style.color = "#16a34a";
        message.textContent =
            "Analysis completed successfully!";

        console.log("Backend response:", result);

    } catch (error) {

        message.style.color = "#dc2626";
        message.textContent = error.message;

    } finally {

        analyzeBtn.disabled = false;
        analyzeBtn.textContent = "Analyze Requirements →";

    }

});
