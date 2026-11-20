/* Inventário dinâmico por divisões.
   O estado vive em `inventario` e é enviado ao servidor como JSON (campo oculto). */
(function () {
  "use strict";

  const dados = JSON.parse(document.getElementById("dados-iniciais").textContent);
  const predefinidas = dados.divisoes || {};
  let inventario = Array.isArray(dados.inventario) ? dados.inventario : [];

  const raiz = document.getElementById("inventario");
  const campo = document.getElementById("campo-inventario");
  const contagem = document.getElementById("contagem");
  const sugeridas = document.getElementById("divisoes-sugeridas");
  let focoPendente = null;

  function el(tag, props, ...filhos) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(props || {})) {
      if (k === "class") n.className = v;
      else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else if (v === true) n.setAttribute(k, "");
      else if (v !== false && v != null) n.setAttribute(k, v);
    }
    filhos.flat().forEach((f) => n.append(f));
    return n;
  }

  const novoObjeto = (descricao) => ({
    descricao: descricao || "", quantidade: 1, necessita_desmontagem: false, fragil: false,
  });

  function sugestoesDe(nome) {
    const chave = Object.keys(predefinidas).find((k) => k.toLowerCase() === (nome || "").trim().toLowerCase());
    return chave ? predefinidas[chave] : [];
  }

  function atualizarResumo() {
    campo.value = JSON.stringify(inventario);
    const objetos = inventario.reduce((t, d) => t + d.objetos.length, 0);
    contagem.textContent = inventario.length
      ? `${inventario.length} ${inventario.length === 1 ? "divisão" : "divisões"}, ${objetos} ${objetos === 1 ? "objeto" : "objetos"}`
      : "";
  }

  function preencherSugestoes(contentor, d) {
    contentor.replaceChildren();
    const jaTem = new Set(d.objetos.map((o) => o.descricao.trim().toLowerCase()));
    sugestoesDe(d.nome).filter((s) => !jaTem.has(s.toLowerCase())).forEach((s) => {
      contentor.append(el("button", {
        type: "button", class: "chip chip-objeto", "aria-label": `Adicionar ${s}`,
        onclick: () => { const o = novoObjeto(s); d.objetos.push(o); render(); },
      }, "+ " + s));
    });
  }

  function linhaObjeto(d, o) {
    const desc = el("input", {
      type: "text", class: "campo", value: o.descricao, list: "lista-objetos", maxlength: 80,
      placeholder: "Objeto, por exemplo Sofá", "aria-label": "Objeto",
      oninput: (e) => { o.descricao = e.target.value; atualizarResumo(); },
    });
    if (o === focoPendente) focoPendente = desc;
    const qtd = el("label", { class: "qtd" }, el("span", {}, "Quantidade"),
      el("input", {
        type: "number", min: 1, max: 999, value: o.quantidade, inputmode: "numeric", "aria-label": "Quantidade",
        oninput: (e) => { o.quantidade = parseInt(e.target.value, 10) || 0; atualizarResumo(); },
      }));
    const marcar = (rotulo, chave) => el("label", { class: "marcar" },
      el("input", { type: "checkbox", checked: o[chave], onchange: (e) => { o[chave] = e.target.checked; atualizarResumo(); } }),
      rotulo);
    return el("div", { class: "objeto-linha" },
      desc, qtd,
      marcar("Desmontagem", "necessita_desmontagem"),
      marcar("Frágil", "fragil"),
      el("button", {
        type: "button", class: "btn btn-perigo", "aria-label": "Remover objeto",
        onclick: () => { d.objetos = d.objetos.filter((x) => x !== o); render(); },
      }, "Remover objeto"));
  }

  function blocoDivisao(d) {
    const chips = el("div", { class: "chips" });
    const nome = el("input", {
      type: "text", value: d.nome, list: "lista-divisoes", maxlength: 60,
      placeholder: "Nome da divisão", "aria-label": "Nome da divisão",
      oninput: (e) => { d.nome = e.target.value; preencherSugestoes(chips, d); atualizarResumo(); },
    });
    preencherSugestoes(chips, d);
    return el("section", { class: "divisao" },
      el("div", { class: "divisao-cabeca" }, nome,
        el("button", {
          type: "button", class: "btn btn-perigo",
          onclick: () => { inventario = inventario.filter((x) => x !== d); render(); },
        }, "Remover divisão")),
      el("div", { class: "divisao-corpo" }, d.objetos.map((o) => linhaObjeto(d, o))),
      el("div", { class: "divisao-rodape" },
        el("button", {
          type: "button", class: "btn btn-secundario btn-pequeno",
          onclick: () => { const o = novoObjeto(); d.objetos.push(o); focoPendente = o; render(); },
        }, "Adicionar objeto"),
        chips));
  }

  function render() {
    raiz.replaceChildren();
    if (!inventario.length) {
      raiz.append(el("p", { class: "inventario-vazio" },
        "Ainda não adicionou nenhuma divisão. Escolha uma abaixo ou crie a sua."));
    }
    inventario.forEach((d) => raiz.append(blocoDivisao(d)));
    atualizarResumo();
    if (focoPendente && focoPendente.focus) { focoPendente.focus(); }
    focoPendente = null;
  }

  function adicionarDivisao(nome) {
    const d = { nome: nome || "", objetos: [] };
    inventario.push(d);
    render();
    const ultima = raiz.querySelector(".divisao:last-child .divisao-cabeca input");
    if (ultima && !nome) ultima.focus();
  }

  Object.keys(predefinidas).forEach((nome) => {
    sugeridas.append(el("button", { type: "button", class: "chip", onclick: () => adicionarDivisao(nome) }, "+ " + nome));
  });
  document.getElementById("btn-nova-divisao").addEventListener("click", () => adicionarDivisao(""));
  document.getElementById("form-orcamento").addEventListener("submit", atualizarResumo);

  render();
})();
