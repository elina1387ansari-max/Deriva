
const input = document.getElementById("functionInput");
const result = document.getElementById("result");
const error = document.getElementById("error");
const solveButton = document.getElementById("solveButton");

async function solveDerivative() {

    const expression = input.value.trim();

    error.textContent = "";
    result.hidden = true;

    if (!expression) {
        error.textContent = "لطفاً ابتدا یک عبارت ریاضی وارد کنید.";
        return;
    }

    solveButton.disabled = true;
    solveButton.textContent = "در حال محاسبه...";

    try {

        const response = await fetch("/solve", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                expression: expression
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "خطا در محاسبه");
        }

        document.getElementById("original").innerHTML =
            `\\[${data.original}\\]`;

        document.getElementById("derivative").innerHTML =
            `\\[${data.derivative}\\]`;

        const stepsContainer = document.getElementById("steps");
        stepsContainer.innerHTML = "";

        data.steps.forEach((step, index) => {

            const stepElement = document.createElement("div");
            stepElement.className = "step";

            const title = document.createElement("h3");
            title.textContent = `مرحله ${index + 1}`;

            const description = document.createElement("p");
            description.textContent = step.description;

            const formula = document.createElement("div");
            formula.className = "step-math";
            formula.innerHTML = `\\[${step.formula}\\]`;

            const answer = document.createElement("div");
            answer.className = "step-math";
            answer.innerHTML = `\\[${step.result}\\]`;

            stepElement.appendChild(title);
            stepElement.appendChild(description);
            stepElement.appendChild(formula);
            stepElement.appendChild(answer);

            stepsContainer.appendChild(stepElement);
        });

        result.hidden = false;

        if (window.MathJax) {
            await MathJax.typesetPromise([result]);
        }

        result.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (err) {

        error.textContent = err.message;

    } finally {

        solveButton.disabled = false;
        solveButton.textContent = "محاسبه مشتق";

    }
}

function clearAll() {

    input.value = "";
    result.hidden = true;
    error.textContent = "";
    input.focus();

}

input.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        solveDerivative();
    }
});
