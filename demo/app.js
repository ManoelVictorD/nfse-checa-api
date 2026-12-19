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

function campo(doc, nome) {
  var todos = doc.getElementsByTagName("*");
  for (var i = 0; i < todos.length; i++) {
    if (todos[i].localName === nome) {
      var t = (todos[i].textContent || "").trim();
      return t || null;
    }
  }
  return null;
}
function temCampo(doc, nome) { return campo(doc, nome) !== null ||
  Array.prototype.some.call(doc.getElementsByTagName("*"), function (e) {
    return e.localName === nome;
  }); }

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
  var doc = new DOMParser().parseFromString(xml, "text/xml");
  if (doc.getElementsByTagName("parsererror").length) {
    achado("XML", "erro", "xml_malformado", "XML malformado.",
      "Confira se o arquivo não está truncado.");
    return { veredito: "invalida", leiaute: null, achados: achados };
  }
  var versao = doc.documentElement.getAttribute("versao");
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
