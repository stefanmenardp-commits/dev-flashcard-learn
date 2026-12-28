const WORDS_API = "/api/words";

const elTbody = document.getElementById("vocab-tbody");
const elEmpty = document.getElementById("vocab-empty");
const elSearch = document.getElementById("filter-search");
const elTag = document.getElementById("filter-tag");
const elLevel = document.getElementById("filter-level");
const elEditModal = document.getElementById("edit-modal");
const elEditForm = document.getElementById("edit-form");
const elEditId = document.getElementById("edit-id");
const elEditWord = document.getElementById("edit-word");
const elEditTranslations = document.getElementById("edit-translations");
const elEditTag = document.getElementById("edit-tag");
const elEditDetail = document.getElementById("edit-detail");
const elEditLevel = document.getElementById("edit-level");
const elEditError = document.getElementById("edit-error");
const elEditCancel = document.getElementById("edit-cancel");

function openEditModal(wordData) {
  elEditId.value = wordData.id;
  elEditWord.value = wordData.word;
  elEditTranslations.value = wordData.translations;
  elEditTag.value = wordData.tag;
  elEditDetail.value = wordData.detail;
  elEditLevel.value = wordData.level;
  elEditError.classList.add("hidden");
  elEditError.textContent = "";
  elEditModal.classList.remove("hidden");
}

function closeEditModal() {
  elEditModal.classList.add("hidden");
}

elEditCancel.addEventListener("click", closeEditModal);
// Fermer en cliquant sur le fond sombre
elEditModal.addEventListener("click", (e) => {
  if (e.target === elEditModal) closeEditModal();
});

async function loadTags() {
  const res = await fetch(`${WORDS_API}/tags`);
  if (!res.ok) {
    console.error("Erreur lors du chargement des tags");
    return;
  }
  const tags = await res.json();

  // On garde seulement l'option par défaut dans les deux menus
  elTag.innerHTML = `<option value="">Tous les tags</option>`;
  elEditTag.innerHTML = `<option value="">Aucun tag</option>`;

  tags.forEach((tag) => {
    const filterOption = document.createElement("option");
    filterOption.value = tag;
    filterOption.textContent = tag;
    elTag.appendChild(filterOption);

    const editOption = document.createElement("option");
    editOption.value = tag;
    editOption.textContent = tag;
    elEditTag.appendChild(editOption);
  });
}

async function fetchWords() {
  const params = new URLSearchParams();
  if (elSearch.value.trim()) params.set("search", elSearch.value.trim());
  if (elTag.value.trim()) params.set("tag", elTag.value.trim());
  if (elLevel.value) params.set("level", elLevel.value);

  const query = params.toString() ? `?${params.toString()}` : "";
  const res = await fetch(`${WORDS_API}${query}`);
  if (!res.ok) {
    console.error("Erreur lors du chargement des mots");
    return;
  }
  const words = await res.json();
  renderRows(words);
}

function renderRows(words) {
  elTbody.innerHTML = "";
  if (!words.length) {
    elEmpty.classList.remove("hidden");
    return;
  }
  elEmpty.classList.add("hidden");

  words.forEach((word) => {
    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-50";
    tr.innerHTML = `
      <td class="px-4 py-3 font-medium text-slate-900">${word.lang_1_word}</td>
      <td class="px-4 py-3 text-slate-600">${(word.lang_2_word || []).join(", ")}</td>
      <td class="px-4 py-3 text-slate-600">${word.tag || "-"}</td>
      <td class="px-4 py-3 text-slate-600">${word.detail || "-"}</td>
      <td class="px-4 py-3"><span class="level-badge level-${word.level}">Niv. ${word.level}</span></td>
      <td class="px-4 py-3 text-right space-x-2 whitespace-nowrap">
        <button class="btn-edit text-xs text-blue-600 hover:underline" data-edit="${word.id}"
          data-word="${word.lang_1_word}"
          data-translations="${(word.lang_2_word || []).join(', ')}"
          data-tag="${word.tag || ''}"
          data-detail="${word.detail || ''}"
          data-level="${word.level ?? ''}">
          Modifier
        </button>
        <button data-delete="${word.id}" class="text-xs text-red-600 hover:underline">Supprimer</button>
      </td>
    `;
    elTbody.appendChild(tr);
  });
}

elTbody.addEventListener("click", async (e) => {
  // --- Suppression ---
  const deleteId = e.target.getAttribute("data-delete");
  if (deleteId && confirm("Supprimer ce mot ?")) {
    await fetch(`${WORDS_API}/${deleteId}`, { method: "DELETE" });
    fetchWords();
    return;
  }

  // --- Ouverture de la modale de modification ---
  const editId = e.target.getAttribute("data-edit");
  if (editId) {
    openEditModal({
      id: editId,
      word: e.target.getAttribute("data-word") || "",
      translations: e.target.getAttribute("data-translations") || "",
      tag: e.target.getAttribute("data-tag") || "",
      detail: e.target.getAttribute("data-detail") || "",
      level: e.target.getAttribute("data-level") || "",
    });
  }
});

elEditForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const editId = elEditId.value;
  const parsedLevel = parseInt(elEditLevel.value.trim(), 10);

  const payload = {
    lang_1_word: elEditWord.value.trim(),
    lang_2_word: elEditTranslations.value
      .split(",")
      .map((t) => t.trim())
      .filter(Boolean),
    tag: elEditTag.value.trim() || null,
    detail: elEditDetail.value.trim() || null,
    level: Number.isNaN(parsedLevel) ? undefined : parsedLevel,
  };

  try {
    const res = await fetch(`${WORDS_API}/${editId}`, {
      method: "PUT", // Remplace par "PATCH" si ta route FastAPI utilise PATCH
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      elEditError.textContent = `Erreur : ${err.detail || res.status}`;
      elEditError.classList.remove("hidden");
      return;
    }

    closeEditModal();
    loadTags();
    fetchWords();
  } catch (err) {
    console.error(err);
    elEditError.textContent = "Impossible de contacter le serveur.";
    elEditError.classList.remove("hidden");
  }
});

let debounce;
[elSearch, elTag, elLevel].forEach((input) => {
  input.addEventListener("input", () => {
    clearTimeout(debounce);
    debounce = setTimeout(fetchWords, 250);
  });
  input.addEventListener("change", fetchWords);
});

loadTags();
fetchWords();