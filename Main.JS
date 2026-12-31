"use strict";

const sentimentForm = document.querySelector("#sentiment-form");
const sentimentInput = document.querySelector("#sentiment-input");
const sentimentResult = document.querySelector("#sentiment-result");
const analyzeButton = document.querySelector("#analyze-button");
const serverStatus = document.querySelector("#server-status");
const exampleButton = document.querySelector("#example-button");
const quickToolsForm = document.querySelector("#quick-tools-form");
const quickToolsResult = document.querySelector("#quick-tools-result");

function showSentimentResult(title, message, kind = "") {
  sentimentResult.className = `result-box ${kind}`.trim();
  sentimentResult.replaceChildren();

  const mark = document.createElement("span");
  mark.className = "result-mark";
  mark.setAttribute("aria-hidden", "true");
  mark.textContent = kind === "is-error" ? "!" : "✦";

  const content = document.createElement("div");
  const heading = document.createElement("strong");
  heading.textContent = title;
  const detail = document.createElement("p");
  detail.textContent = message;
  content.append(heading, detail);
  sentimentResult.append(mark, content);
}

async function checkPythonServer() {
  try {
    const response = await fetch("/api/status");
    if (!response.ok) {
      throw new Error(`Python server returned ${response.status}.`);
    }

    const status = await response.json();
    serverStatus.textContent = status.status === "ready" ? "Python model ready" : "Python model unavailable";
    serverStatus.classList.toggle("is-error", status.status !== "ready");
    serverStatus.classList.toggle("is-running", status.status !== "ready");
  } catch (error) {
    serverStatus.textContent = "Python server offline";
    serverStatus.classList.add("is-error");
    serverStatus.classList.remove("is-running");
    showSentimentResult("Python server is not running", "Start MAHFIRSTTORCHPROJECT.py, then refresh this page.", "is-error");
  }
}

sentimentForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = sentimentInput.value.trim();
  if (!text) {
    showSentimentResult("Enter some text first", "The model needs a phrase to analyze.", "is-error");
    sentimentInput.focus();
    return;
  }

  analyzeButton.disabled = true;
  analyzeButton.textContent = "Analyzing…";
  showSentimentResult("Running the model…", "Sending this phrase to your local Python server.");

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.error || `Python server returned ${response.status}.`);
    }

    showSentimentResult(
      `${result.sentiment} sentiment`,
      `${result.confidence.toFixed(1)}% model confidence for “${text}”.`,
      result.sentiment === "Positive" ? "is-positive" : "is-negative"
    );
  } catch (error) {
    showSentimentResult("Could not analyze this phrase", error.message, "is-error");
  } finally {
    analyzeButton.disabled = false;
    analyzeButton.textContent = "Analyze sentiment";
  }
});

exampleButton.addEventListener("click", () => {
  sentimentInput.value = "I love this so much";
  sentimentInput.focus();
});

quickToolsForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const number = Number(document.querySelector("#number-input").value);
  const word = document.querySelector("#word-input").value.trim();
  if (!Number.isFinite(number) || !word) {
    quickToolsResult.textContent = "Enter a valid number and a word.";
    return;
  }

  quickToolsResult.replaceChildren();
  const triple = document.createElement("strong");
  triple.textContent = `Tripled number: ${number * 3}`;
  const shout = document.createElement("span");
  shout.textContent = `Shouted word: ${word.toUpperCase()}!`;
  quickToolsResult.append(triple, shout);
});

checkPythonServer();
