/*
 * Inventário dinâmico por divisões.
 *
 * - O estado (lista de divisões e objetos) vive num array em memória.
 * - O DOM é construído só com createElement/textContent (nunca innerHTML com
 *   dados do utilizador), para evitar injeção de código.
 * - Antes de submeter, o inventário é convertido em JSON e colocado num campo
 *   oculto. O servidor volta a validar tudo.
 */
(function () {
  "use strict";

  var app = document.getElementById("inventario-app");
  var campoJson = document.getElementById("inventario_json");
  var lista = document.getElementById("lista-divisoes");
  var contador = document.getElementById("contador");
  var formulario = document.getElementById("form-orcamento");
  if (!app || !campoJson || !lista || !formulario) { return; }

  var config = JSON.parse(app.getAttribute("data-config") || "{}");
  var sugestoesPorDivisao = config.divisoes || {};
  var MAX_QTD = config.maxQuantidade || 999;
  var MAX_DIV = config.maxDivisoes || 30;
  var proximoId = 1;

  /* ------------------------------ Estado ------------------------------ */
  function novoObjeto(descricao) {
    return { id: proximoId++, descricao: descricao || "", quantidade: 1,
             necessita_desmontagem: false, fragil: false };
  }

  function novaDivisao(nome) {
    return { id: proximoId++, nome: nome || "", objetos: [] };
  }

  var divisoes = carregarEstadoInicial();

  function carregarEstadoInicial() {
    // Ao voltar de um erro de validação, o servidor devolve o inventário enviado.
    var dados;
    try { dados = JSON.parse(campoJson.value || "[]"); } catch (e) { dados = []; }
    if (!Array.isArray(dados)) { dados = []; }
    return dados.map(function (d) {
      var div = novaDivisao(typeof d.nome === "string" ? d.nome : "");
      var objetos = Array.isArray(d.objetos) ? d.objetos : [];
      div.objetos = objetos.map(function (o) {
        var obj = novoObjeto(typeof o.descricao === "string" ? o.descricao : "");
        var q = parseInt(o.quantidade, 10);
        obj.quantidade = isNaN(q) ? "" : q;
        obj.necessita_desmontagem = !!o.necessita_desmontagem;
        obj.fragil = !!o.fragil;
        return obj;
      });
      return div;
    });
  }

  function procurarDivisao(id) {
    for (var i = 0; i < divisoes.length; i++) { if (divisoes[i].id === id) { return divisoes[i]; } }
    return null;
  }

  function normalizar(texto) {
    return String(texto || "").trim().replace(/\s+/g, " ").toLowerCase();
  }

  function sugestoesPara(nomeDivisao) {
    var chave = normalizar(nomeDivisao);
    for (var nome in sugestoesPorDivisao) {
      if (Object.prototype.hasOwnProperty.call(sugestoesPorDivisao, nome) && normalizar(nome) === chave) {
        return sugestoesPorDivisao[nome];
      }
    }
    return [];
  }

  /* --------------------------- Utilitários DOM --------------------------- */
  function el(tag, atributos, filhos) {
    var no = document.createElement(tag);
    if (atributos) {
      Object.keys(atributos).forEach(function (k) {
        if (k === "texto") { no.textContent = atributos[k]; }
        else if (k === "classe") { no.className = atributos[k]; }
        else { no.setAttribute(k, atributos[k]); }
      });
    }
    (filhos || []).forEach(function (f) { if (f) { no.appendChild(f); } });
    return no;
  }

  /* ----------------------------- Desenho ----------------------------- */
  function desenhar(focar) {
    while (lista.firstChild) { lista.removeChild(lista.firstChild); }

    if (!divisoes.length) {
      lista.appendChild(el("p", { classe: "inventario__vazio",
        texto: "Ainda não adicionou divisões. Comece por escolher uma divisão abaixo." }));
    }

    divisoes.forEach(function (div, indice) { lista.appendChild(desenharDivisao(div, indice)); });
    atualizarContador();
    atualizarJson();

    if (focar) {
      var alvo = document.getElementById(focar);
      if (alvo) { alvo.focus(); }
    }
  }

  function desenharDivisao(div, indice) {
    var idNome = "div-nome-" + div.id;
    var cartao = el("section", { classe: "divisao", "data-id": div.id, "aria-labelledby": idNome + "-titulo" });

    var titulo = el("h3", { classe: "divisao__titulo", id: idNome + "-titulo",
      texto: "Divisão " + (indice + 1) + (div.nome ? " · " + div.nome : "") });

    var campoNome = el("input", { id: idNome, type: "text", list: "lista-nomes-divisoes",
      value: div.nome, maxlength: "60", autocomplete: "off", placeholder: "Ex.: Sala, Quarto 2…" });
    campoNome.addEventListener("input", function () {
      div.nome = campoNome.value;
      titulo.textContent = "Divisão " + (indice + 1) + (div.nome.trim() ? " · " + div.nome.trim() : "");
      atualizarJson();
    });
    // Só volta a desenhar se as sugestões mudarem (ex.: escreveu "Cozinha").
    var sugestoesAtuais = sugestoesPara(div.nome).join("|");
    campoNome.addEventListener("change", function () {
      if (sugestoesPara(div.nome).join("|") !== sugestoesAtuais) { desenhar(); }
    });

    var cabecalho = el("div", { classe: "divisao__cabecalho" }, [
      titulo,
      el("div", { classe: "campo campo--compacto" }, [
        el("label", { "for": idNome, texto: "Nome da divisão" }), campoNome
      ])
    ]);
    cartao.appendChild(cabecalho);

    // Objetos
    var listaObjetos = el("ul", { classe: "objetos" });
    if (!div.objetos.length) {
      listaObjetos.appendChild(el("li", { classe: "objetos__vazio", texto: "Sem objetos nesta divisão." }));
    }
    div.objetos.forEach(function (obj, j) { listaObjetos.appendChild(desenharObjeto(div, obj, j)); });
    cartao.appendChild(listaObjetos);

    // Sugestões de objetos para a divisão
    var sugestoes = sugestoesPara(div.nome);
    if (sugestoes.length) {
      var grupoId = "sug-" + div.id;
      var botoes = el("div", { classe: "sugestoes__botoes", role: "group", "aria-labelledby": grupoId });
      sugestoes.forEach(function (nome) {
        var b = el("button", { type: "button", classe: "chip chip--pequeno", texto: "+ " + nome,
          "aria-label": "Adicionar " + nome + " a " + (div.nome || "esta divisão") });
        b.addEventListener("click", function () {
          var obj = novoObjeto(nome);
          div.objetos.push(obj);
          desenhar("obj-qtd-" + obj.id);
        });
        botoes.appendChild(b);
      });
      cartao.appendChild(el("div", { classe: "sugestoes" }, [
        el("p", { classe: "sugestoes__titulo", id: grupoId, texto: "Sugestões" }), botoes
      ]));
    }

    var botaoObjeto = el("button", { type: "button", classe: "botao botao--secundario botao--largo",
      texto: "+ Adicionar objeto" });
    botaoObjeto.addEventListener("click", function () {
      var obj = novoObjeto("");
      div.objetos.push(obj);
      desenhar("obj-desc-" + obj.id);
    });

    var botaoRemover = el("button", { type: "button", classe: "botao botao--perigo botao--largo",
      texto: "Remover divisão", "aria-label": "Remover divisão " + (div.nome || (indice + 1)) });
    botaoRemover.addEventListener("click", function () {
      divisoes = divisoes.filter(function (d) { return d.id !== div.id; });
      desenhar();
      var primeiro = document.querySelector("[data-add-divisao]");
      if (primeiro) { primeiro.focus(); }
    });

    cartao.appendChild(el("div", { classe: "divisao__acoes" }, [botaoObjeto, botaoRemover]));
    return cartao;
  }

  function desenharObjeto(div, obj, j) {
    var idDesc = "obj-desc-" + obj.id;
    var idQtd = "obj-qtd-" + obj.id;
    var idDesm = "obj-desm-" + obj.id;
    var idFrag = "obj-frag-" + obj.id;

    var desc = el("input", { id: idDesc, type: "text", list: "lista-objetos", value: obj.descricao,
      maxlength: "80", autocomplete: "off", placeholder: "Ex.: Sofá" });
    desc.addEventListener("input", function () { obj.descricao = desc.value; atualizarJson(); });

    var qtd = el("input", { id: idQtd, type: "number", min: "1", max: String(MAX_QTD), step: "1",
      inputmode: "numeric", value: String(obj.quantidade) });
    qtd.addEventListener("input", function () {
      var v = parseInt(qtd.value, 10);
      obj.quantidade = isNaN(v) ? "" : v;
      atualizarContador();
      atualizarJson();
    });

    var desm = el("input", { id: idDesm, type: "checkbox" });
    desm.checked = obj.necessita_desmontagem;
    desm.addEventListener("change", function () { obj.necessita_desmontagem = desm.checked; atualizarJson(); });

    var frag = el("input", { id: idFrag, type: "checkbox" });
    frag.checked = obj.fragil;
    frag.addEventListener("change", function () { obj.fragil = frag.checked; atualizarJson(); });

    var remover = el("button", { type: "button", classe: "botao botao--remover",
      "aria-label": "Remover " + (obj.descricao || "objeto " + (j + 1)) }, [
      el("span", { "aria-hidden": "true", texto: "×" }), el("span", { classe: "botao__texto", texto: "Remover" })
    ]);
    remover.addEventListener("click", function () {
      div.objetos = div.objetos.filter(function (o) { return o.id !== obj.id; });
      desenhar();
    });

    return el("li", { classe: "objeto" }, [
      el("div", { classe: "campo objeto__desc" }, [el("label", { "for": idDesc, texto: "Objeto" }), desc]),
      el("div", { classe: "campo objeto__qtd" }, [el("label", { "for": idQtd, texto: "Quantidade" }), qtd]),
      el("div", { classe: "objeto__opcoes" }, [
        el("label", { classe: "opcao", "for": idDesm }, [desm, el("span", { texto: "Desmontagem" })]),
        el("label", { classe: "opcao", "for": idFrag }, [frag, el("span", { texto: "Frágil" })])
      ]),
      remover
    ]);
  }

  function atualizarContador() {
    var n = divisoes.length;
    var m = 0;
    divisoes.forEach(function (d) {
      d.objetos.forEach(function (o) { m += (parseInt(o.quantidade, 10) > 0 ? parseInt(o.quantidade, 10) : 0); });
    });
    contador.textContent = n + (n === 1 ? " divisão, " : " divisões, ") + m + (m === 1 ? " objeto" : " objetos");
  }

  function atualizarJson() {
    campoJson.value = JSON.stringify(divisoes.map(function (d) {
      return {
        nome: d.nome,
        objetos: d.objetos.map(function (o) {
          return { descricao: o.descricao, quantidade: o.quantidade,
                   necessita_desmontagem: o.necessita_desmontagem, fragil: o.fragil };
        })
      };
    }));
  }

  /* ----------------------------- Eventos ----------------------------- */
  document.querySelectorAll("[data-add-divisao]").forEach(function (botao) {
    botao.addEventListener("click", function () {
      if (divisoes.length >= MAX_DIV) { return; }
      var div = novaDivisao(botao.getAttribute("data-add-divisao"));
      divisoes.push(div);
      desenhar(div.nome ? null : "div-nome-" + div.id);
      var cartao = lista.querySelector('[data-id="' + div.id + '"]');
      if (cartao && div.nome) {
        cartao.scrollIntoView({ block: "nearest", behavior: "smooth" });
        var b = cartao.querySelector(".sugestoes .chip");
        if (b) { b.focus({ preventScroll: true }); }
      }
    });
  });

  formulario.addEventListener("submit", function () { atualizarJson(); });

  // Quando o utilizador corrige um campo com erro, retira o destaque vermelho.
  formulario.querySelectorAll(".campo--erro input").forEach(function (campo) {
    campo.addEventListener("input", function () {
      var caixa = campo.closest(".campo");
      if (!caixa) { return; }
      caixa.classList.remove("campo--erro");
      campo.removeAttribute("aria-invalid");
      var msg = caixa.querySelector(".campo__erro");
      if (msg) { msg.hidden = true; }
    }, { once: true });
  });

  desenhar();

  // Se o servidor devolveu erros, leva o foco para o resumo de erros.
  var resumoErros = document.getElementById("resumo-erros");
  if (resumoErros) { resumoErros.focus(); }
})();
