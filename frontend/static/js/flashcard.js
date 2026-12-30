// Adapte ces deux URLs si tu nommes différemment les routes de ton routeur session
const SESSION_NEXT_URL = "/api/session_cart/next";
// const SESSION_ANSWER_URL = "/api/session_cart/answer";

let currentWord = null;
let isFlipped = false;

const elContainer = document.getElementById("card-container");
const elEmpty = document.getElementById("empty-state");
const elInner = document.getElementById("flashcard-inner");
const elWord = document.getElementById("card-word");
const elTag = document.getElementById("card-tag");
const elTranslations = document.getElementById("card-translations");
const elDetail = document.getElementById("card-detail");
const elMeta = document.getElementById("card-meta");

const btnFlip = document.getElementById("btn-flip");
const btnCorrect = document.getElementById("btn-correct");
const btnWrong = document.getElementById("btn-wrong");
const btnAudio = document.getElementById("btn-audio");

function setFlipped(state) {
  isFlipped = state;
  elInner.classList.toggle("is-flipped", isFlipped);
  btnCorrect.disabled = !isFlipped;
  btnWrong.disabled = !isFlipped;
}

function renderCard(word) {
  currentWord = word;
  setFlipped(false);

  elContainer.classList.remove("hidden");
  elEmpty.classList.add("hidden");

  elWord.textContent = word.lang_1_word;
  elTag.textContent = word.tag || "";
  elDetail.textContent = word.detail || "";

  elTranslations.innerHTML = "";
  (word.lang_2_word || []).forEach((trad) => {
    const p = document.createElement("p");
    p.textContent = trad;
    elTranslations.appendChild(p);
  });

  elMeta.className = `level-badge level-${word.level}`;
  elMeta.textContent = `Niveau ${word.level}`;
}

function showEmpty() {
  currentWord = null;
  elContainer.classList.add("hidden");
  elEmpty.classList.remove("hidden");
  elMeta.classList.add("hidden");
}

async function loadNextWord() {
  try {
    const res = await fetch(SESSION_NEXT_URL);
    if (res.status === 204 || res.status === 404) {
      showEmpty();
      return;
    }
    if (!res.ok) throw new Error("Impossible de charger le mot suivant.");
    const data = await res.json();
    if (!data || !data.id) {
      showEmpty();
      return;
    }
    renderCard(data);
  } catch (err) {
    console.error(err);
    showEmpty();
  }
}

const FLIP_DELAY_MS = 100; // Adapte cette valeur à la durée de ta transition CSS (en ms)

async function sendAnswer(isCorrect) {
  if (!currentWord) return;

  // 1. On retourne la carte tout de suite (ça désactive aussi les boutons)
  setFlipped(false);

  try {
    // 2. On envoie la réponse au backend
    const res = await fetch(`/api/session_cart/${currentWord.id}/answer`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ word_id: currentWord.id, is_correct: isCorrect }),
    });
    if (!res.ok) throw new Error("Erreur lors de la validation.");

    // 3. On attend la fin de l'animation de retournement avant d'afficher le mot suivant
    await new Promise((resolve) => setTimeout(resolve, FLIP_DELAY_MS));
    await loadNextWord();
  } catch (err) {
    console.error(err);
  }
}

function speakWord() {
  if (!currentWord || !("speechSynthesis" in window)) return;
  const utter = new SpeechSynthesisUtterance(currentWord.lang_1_word);
  utter.lang = "en-US";
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utter);
}

elInner.addEventListener("click", (e) => {
  if (e.target.closest("#btn-audio")) return;
  setFlipped(!isFlipped);
});

btnFlip.addEventListener("click", () => setFlipped(!isFlipped));
btnCorrect.addEventListener("click", () => sendAnswer(true));
btnWrong.addEventListener("click", () => sendAnswer(false));
btnAudio.addEventListener("click", (e) => {
  e.stopPropagation();
  speakWord();
});

document.addEventListener("keydown", (e) => {
  if (e.code === "Space") {
    e.preventDefault();
    setFlipped(!isFlipped);
  }
});

loadNextWord();