"use strict";
/* nfse-checa-api — checador no navegador: mesma lógica essencial da API,
   sobre o XML colado ou os exemplos fictícios. Nada sai desta página. */

var dados = null;
var checagens = 0;
var FONTE = "NT 009 v1.02 (regras de 14/12/2026)";

function el(id) { return document.getElementById(id); }
function texto(tag, classe, conteudo) {
  var n = document.createElement(tag);
  if (classe) { n.className = classe; }
  n.textContent = conteudo;
  return n;
}

/* Parser XML estrito e inerte (CodeQL js/xss-through-dom #31,
   2026-12-19): o texto colado NUNCA e reinterpretado como HTML/DOM.
   Sem parser de DOM e sem insercao de HTML: este analisador so tokeniza tags,
   atributos e texto, valida o fechamento e devolve campos como
   strings, que a tela exibe exclusivamente via textContent.
   DTD/entidade ja e recusado antes (anti-XXE); aqui so entidades
   predefinidas e numericas sao decodificadas, qualquer outra
   torna o XML malformado. */
function decodificarEntidades(texto) {
  var valida = /&(#x[0-9a-fA-F]+|#[0-9]+|lt|gt|amp|apos|quot);/g;
  if (texto.replace(valida, "").indexOf("&") !== -1) { return null; }
  var ok = true;
  var saida = texto.replace(valida, function (inteiro, corpo) {
    if (corpo === "lt") { return "<"; }
    if (corpo === "gt") { return ">"; }
    if (corpo === "amp") { return "&"; }
    if (corpo === "apos") { return "'"; }
    if (corpo === "quot") { return "\""; }
    var codigo = corpo.charAt(1) === "x"
      ? parseInt(corpo.slice(2), 16) : parseInt(corpo.slice(1), 10);
    if (!isFinite(codigo) || codigo < 1 || codigo > 0x10FFFF ||
        (codigo >= 0xD800 && codigo <= 0xDFFF)) { ok = false; return inteiro; }
    return String.fromCodePoint(codigo);
  });
  return ok ? saida : null;
}
function nomeLocal(nome) {
  var partes = nome.split(":");
  return partes[partes.length - 1];
}
function analisarXml(xml) {
  var campos = {};
  var presentes = {};
  var pilha = [];
  var versao = null;
  var raizVista = false;
  var i = 0;
  var nomeRe = /^[A-Za-z_][A-Za-z0-9_.:-]*/;
  function registrar(no) {
    presentes[no.nome] = true;
    if (!(no.nome in campos)) { campos[no.nome] = no.texto; }
    if (pilha.length) { pilha[pilha.length - 1].texto += no.texto; }
  }
  while (i < xml.length) {
    var lt = xml.indexOf("<", i);
    if (lt === -1) { lt = xml.length; }
    if (lt > i) {
      var bruto = xml.slice(i, lt);
      if (bruto.indexOf("]]>") !== -1) { return null; }
      var texto = decodificarEntidades(bruto);
      if (texto === null) { return null; }
      if (pilha.length) { pilha[pilha.length - 1].texto += texto; }
      else if (texto.trim()) { return null; }
      i = lt;
      continue;
    }
    if (xml.startsWith("<!--", i)) {
      var fimComentario = xml.indexOf("-->", i + 4);
      if (fimComentario === -1) { return null; }
      i = fimComentario + 3;
      continue;
    }
    if (xml.startsWith("<![CDATA[", i)) {
      if (!pilha.length) { return null; }
      var fimCdata = xml.indexOf("]]>", i + 9);
      if (fimCdata === -1) { return null; }
      pilha[pilha.length - 1].texto += xml.slice(i + 9, fimCdata);
      i = fimCdata + 3;
      continue;
    }
    if (xml.startsWith("<?", i)) {
      var fimPi = xml.indexOf("?>", i + 2);
      if (fimPi === -1) { return null; }
      i = fimPi + 2;
      continue;
    }
    if (xml.startsWith("<!", i)) { return null; }
    if (xml.startsWith("</", i)) {
      var fecha = /^<\/([A-Za-z_][A-Za-z0-9_.:-]*)\s*>/.exec(xml.slice(i));
      if (!fecha || !pilha.length) { return null; }
      var no = pilha.pop();
      if (no.nomeBruto !== fecha[1]) { return null; }
      registrar(no);
      i += fecha[0].length;
      continue;
    }
    var abre = /^<([A-Za-z_][A-Za-z0-9_.:-]*)/.exec(xml.slice(i));
    if (!abre) { return null; }
    var j = i + abre[0].length;
    var atributos = {};
    var autoFecha = false;
    for (;;) {
      while (j < xml.length && /\s/.test(xml.charAt(j))) { j += 1; }
      if (xml.startsWith("/>", j)) { autoFecha = true; j += 2; break; }
      if (xml.charAt(j) === ">") { j += 1; break; }
      var attr = nomeRe.exec(xml.slice(j));
      if (!attr) { return null; }
      j += attr[0].length;
      while (j < xml.length && /\s/.test(xml.charAt(j))) { j += 1; }
      if (xml.charAt(j) !== "=") { return null; }
      j += 1;
      while (j < xml.length && /\s/.test(xml.charAt(j))) { j += 1; }
      var aspa = xml.charAt(j);
      if (aspa !== "\"" && aspa !== "'") { return null; }
      var fimValor = xml.indexOf(aspa, j + 1);
      if (fimValor === -1) { return null; }
      var valorBruto = xml.slice(j + 1, fimValor);
      if (valorBruto.indexOf("<") !== -1) { return null; }
      var valor = decodificarEntidades(valorBruto);
      if (valor === null) { return null; }
      if (attr[0] in atributos) { return null; }
      atributos[attr[0]] = valor;
      j = fimValor + 1;
    }
    if (!pilha.length) {
      if (raizVista) { return null; }
      raizVista = true;
      versao = ("versao" in atributos) ? atributos.versao : null;
    }
    var novo = { nome: nomeLocal(abre[1]), nomeBruto: abre[1], texto: "" };
    if (autoFecha) { registrar(novo); } else { pilha.push(novo); }
    i = j;
  }
  if (!raizVista || pilha.length) { return null; }
  return { versao: versao, campos: campos, presentes: presentes };
}
function campo(doc, nome) {
  if (!(nome in doc.campos)) { return null; }
  var t = (doc.campos[nome] || "").trim();
  return t || null;
}
function temCampo(doc, nome) { return nome in doc.presentes; }

function checar(xml, referencia) {
  if (typeof xml !== "string" || xml.length > 262144) { return { veredito: "invalida", leiaute: null, achados: [{ regra: "XML", severidade: "erro", campo: "xml_grande_demais", mensagem: "XML acima de 256 KiB recusado (mesmo teto da API).", corrigir: "Enviar uma nota por vez.", fonte: FONTE }] }; }
  var achados = [];
  function achado(regra, severidade, campoNome, mensagem, corrigir) {
    achados.push({ regra: regra, severidade: severidade, campo: campoNome,
      mensagem: mensagem, corrigir: corrigir, fonte: FONTE });
  }
  if (/<!doctype|<!entity/i.test(xml)) {
    achado("XML", "erro", "xml_com_dtd_ou_entidade",
      "XML com DTD/entidade recusado (proteção anti-XXE).",
      "Enviar o XML original da NFS-e/DPS, sem DTD.");
    return { veredito: "invalida", leiaute: null, achados: achados };
  }
  var doc = analisarXml(xml);
  if (!doc) {
    achado("XML", "erro", "xml_malformado", "XML malformado.",
      "Confira se o arquivo não está truncado.");
    return { veredito: "invalida", leiaute: null, achados: achados };
  }
  var versao = doc.versao;
  var cst = campo(doc, "CST");
  var cclass = campo(doc, "cClassTrib");
  var grupo = temCampo(doc, "gIBSCBS");
  var leiaute = versao || (grupo || cst || cclass ? "1.02 (inferido)" : "1.01 ou anterior (inferido)");
  if (!temCampo(doc, "infNFSe") && !temCampo(doc, "infDPS")) {
    achado("NFSE017", "erro", "infNFSe/infDPS",
      "O XML não traz infNFSe nem infDPS.", "Confira se é NFS-e/DPS nacional.");
  }
  if (String(leiaute).indexOf("1.01") === 0) {
    achado("NFSE018", "alerta", "versao", "Leiaute antigo em transição.",
      "Adequar ao 1.02 até 01/01/2027.");
  }
  if (!grupo && !cst && !cclass) {
    achado("NFSE001", referencia >= "2027-01-01" ? "erro" : "alerta",
      "gIBSCBS/CST/cClassTrib",
      "Nota sem IBS/CBS: já é desconformidade (sem recusa até 31/12/2026).",
      "Emitir no leiaute 1.02 com CST, cClassTrib, cIndOp e gIBSCBS.");
  } else {
    if (!cst) { achado("NFSE002", "erro", "CST", "Falta o CST.", "Informar o CST da NT 009."); }
    if (!cclass) { achado("NFSE003", "erro", "cClassTrib", "Falta o cClassTrib.", "Informar o cClassTrib."); }
    var dispensa = ["400", "410", "820"].indexOf(cst) >= 0;
    if (dispensa && grupo) {
      achado("NFSE005", "erro", "gIBSCBS",
        "CST " + cst + " dispensa o grupo, mas o gIBSCBS foi informado.",
        "Remover o grupo gIBSCBS para este CST.");
    }
    if (!dispensa && !campo(doc, "cIndOp")) {
      achado("NFSE004", "erro", "cIndOp", "Falta o cIndOp.", "Informar o cIndOp do Anexo VII.");
    }
    if (grupo && !dispensa && (!campo(doc, "vIBS") || !campo(doc, "vCBS"))) {
      achado("NFSE007", "alerta", "vIBS/vCBS", "Grupo sem vIBS e/ou vCBS.",
        "Informar os valores de IBS e CBS.");
    }
  }
  var opSimp = campo(doc, "opSimpNac");
  if (["2", "3", "4"].indexOf(opSimp) >= 0 &&
      (!campo(doc, "regApIBSCBSSN") || !campo(doc, "cAtvSN"))) {
    achado("NFSE008", "alerta", "regApIBSCBSSN/cAtvSN",
      "Optante do Simples sem os campos novos (release 4, 24/12/2026).",
      "Informar regime de apuração e código de atividade do Simples.");
  }
  var veredito = "conforme";
  achados.forEach(function (a) {
    if (a.severidade === "erro") { veredito = "desconforme"; }
    else if (veredito === "conforme") { veredito = "conforme_com_alertas"; }
  });
  return { veredito: veredito, leiaute: leiaute, achados: achados,
    campos: { cst: cst, c_class_trib: cclass, c_ind_op: campo(doc, "cIndOp"),
      serie: campo(doc, "serie"), numero: campo(doc, "nDPS") || campo(doc, "nNFSe") } };
}

function mostrar(nome) {
  var xml = el("xml").value;
  var referencia = el("data-ref").value || "2026-12-14";
  if (!xml.trim()) {
    el("mensagem").textContent = "Cole um XML ou escolha um exemplo fictício.";
    return;
  }
  checagens += 1;
  el("contador-checagens").textContent = String(checagens);
  var resultado = checar(xml, referencia);
  resultado.nome = nome || "nota-colada.xml";
  var caixa = el("resultados");
  caixa.textContent = "";
  el("mensagem").textContent = "Veredito: " + resultado.veredito +
    " · leiaute " + (resultado.leiaute || "ilegível") +
    " · referência " + referencia;
  var cartao = document.createElement("article");
  cartao.className = "cartao " + resultado.veredito;
  cartao.appendChild(texto("h3", "", resultado.nome));
  var linha = document.createElement("p");
  linha.appendChild(texto("span", "etiqueta" +
    (resultado.veredito === "conforme" ? "" :
     resultado.veredito === "conforme_com_alertas" ? " alerta" : " erro"),
    resultado.veredito));
  linha.appendChild(texto("span", "etiqueta", "leiaute " + (resultado.leiaute || "—")));
  cartao.appendChild(linha);
  if (!resultado.achados.length) {
    cartao.appendChild(texto("p", "",
      "Nenhuma falta encontrada nas regras conferidas. (Não substitui a " +
      "validação oficial de schema da Sefin Nacional/ADN.)"));
  } else {
    var lista = document.createElement("ul");
    resultado.achados.forEach(function (a) {
      var item = document.createElement("li");
      item.appendChild(texto("strong", "", "[" + a.severidade + "] " + a.regra + " " + a.campo + ": "));
      item.appendChild(document.createTextNode(a.mensagem + " Corrigir: " + a.corrigir));
      lista.appendChild(item);
    });
    cartao.appendChild(lista);
  }
  caixa.appendChild(cartao);
  el("json").textContent = JSON.stringify(
    { data_referencia: referencia, resultado: resultado }, null, 2);
}

fetch("demo-data.json")
  .then(function (r) { return r.json(); })
  .then(function (json) {
    dados = json;
    el("contador-exemplos").textContent = String(dados.exemplos.length);
    el("botao-checar").addEventListener("click", function () { mostrar(); });
    document.querySelectorAll(".atalhos button").forEach(function (b) {
      b.addEventListener("click", function () {
        var exemplo = dados.exemplos[Number(b.getAttribute("data-exemplo"))];
        el("xml").value = exemplo.xml;
        mostrar(exemplo.nome);
      });
    });
    el("xml").value = dados.exemplos[0].xml;
    mostrar(dados.exemplos[0].nome);
    checagens = 0;
    el("contador-checagens").textContent = "0";
  })
  .catch(function () {
    el("mensagem").textContent = "Não foi possível carregar os exemplos fictícios.";
  });
document.querySelector?.("[data-estado=\"carregando\"]")?.remove();
