const WORDS_API = "/api/words";

const elTbody = document.getElementById("vocab-tbody");
const elEmpty = document.getElementById("vocab-empty");
const elSearch = document.getElementById("filter-search");
const elTag = document.getElementById("filter-tag");
const elLevel = document.getElementById("filter-level");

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
      <td class="px-4 py-3"><span class="level-badge level-${word.level}">Niv. ${word.level}</span></td>
      <td class="px-4 py-3 text-right space-x-2 whitespace-nowrap">
        <button data-reset="${word.id}" class="text-xs text-indigo-600 hover:underline">Reset</button>
        <button data-delete="${word.id}" class="text-xs text-red-600 hover:underline">Supprimer</button>
      </td>
    `;
    elTbody.appendChild(tr);
  });
}

elTbody.addEventListener("click", async (e) => {
  const resetId = e.target.getAttribute("data-reset");
  const deleteId = e.target.getAttribute("data-delete");

  if (resetId) {
    await fetch(`${WORDS_API}/${resetId}/reset`, { method: "POST" });
    fetchWords();
  }

  if (deleteId && confirm("Supprimer ce mot ?")) {
    await fetch(`${WORDS_API}/${deleteId}`, { method: "DELETE" });
    fetchWords();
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

fetchWords();