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

/* Parser XML minimo e estrito (correcao js/xss-through-dom): o texto
   colado nunca e reinterpretado como HTML nem inserido na pagina.
   Sem DOMParser e sem innerHTML: elementos viram objetos simples e a
   saida usa apenas textContent/createTextNode. DTD/entidade ja e
   recusado antes; aqui, tag desencontrada, raiz dupla, atributo sem
   aspas ou entidade desconhecida resultam em XML malformado. */
function decodificarXml(texto) {
  var saida = texto.replace(/&(#x[0-9a-fA-F]+|#[0-9]+|amp|lt|gt|quot|apos);/g,
    function (trecho, entidade) {
      if (entidade === "amp") { return "&"; }
      if (entidade === "lt") { return "<"; }
      if (entidade === "gt") { return ">"; }
      if (entidade === "quot") { return "\""; }
      if (entidade === "apos") { return "'"; }
      var codigo = entidade.charAt(1) === "x" ?
        parseInt(entidade.slice(2), 16) : parseInt(entidade.slice(1), 10);
      if (!isFinite(codigo) || codigo <= 0 || codigo > 0x10FFFF) {
        throw new Error("entidade invalida");
      }
      return String.fromCodePoint(codigo);
    });
  if (saida.indexOf("&") >= 0) { throw new Error("entidade desconhecida"); }
  return saida;
}
function nomeLocal(nome) {
  var partes = nome.split(":");
  return partes[partes.length - 1];
}
function analisarXml(xml) {
  try {
    var i = 0, pilha = [], raiz = null, elementos = [];
    function textoSolto(trecho) {
      if (!trecho) { return; }
      if (!pilha.length) {
        if (trecho.trim()) { throw new Error("texto fora da raiz"); }
        return;
      }
      pilha[pilha.length - 1].partes.push(decodificarXml(trecho));
    }
    while (i < xml.length) {
      var abre = xml.indexOf("<", i);
      if (abre < 0) { textoSolto(xml.slice(i)); break; }
      textoSolto(xml.slice(i, abre));
      if (xml.startsWith("<!--", abre)) {
        var fimComentario = xml.indexOf("-->", abre + 4);
        if (fimComentario < 0) { throw new Error("comentario aberto"); }
        i = fimComentario + 3; continue;
      }
      if (xml.startsWith("<![CDATA[", abre)) {
        var fimCdata = xml.indexOf("]]>", abre + 9);
        if (fimCdata < 0 || !pilha.length) { throw new Error("cdata invalido"); }
        pilha[pilha.length - 1].partes.push(xml.slice(abre + 9, fimCdata));
        i = fimCdata + 3; continue;
      }
      if (xml.startsWith("<?", abre)) {
        var fimPi = xml.indexOf("?>", abre + 2);
        if (fimPi < 0) { throw new Error("instrucao aberta"); }
        i = fimPi + 2; continue;
      }
      if (xml.startsWith("<!", abre)) { throw new Error("declaracao recusada"); }
      var fecha = abre + 1, aspas = null;
      while (fecha < xml.length) {
        var ch = xml.charAt(fecha);
        if (aspas) { if (ch === aspas) { aspas = null; } }
        else if (ch === "\"" || ch === "'") { aspas = ch; }
        else if (ch === ">") { break; }
        fecha += 1;
      }
      if (fecha >= xml.length || aspas) { throw new Error("tag aberta"); }
      var dentro = xml.slice(abre + 1, fecha);
      i = fecha + 1;
      if (dentro.charAt(0) === "/") {
        var nomeFecha = dentro.slice(1).trim();
        if (!/^[A-Za-z_][\w:.-]*$/.test(nomeFecha) || !pilha.length ||
            pilha[pilha.length - 1].nomeCompleto !== nomeFecha) {
          throw new Error("fechamento desencontrado");
        }
        pilha.pop(); continue;
      }
      var autoFecha = /\/\s*$/.test(dentro);
      if (autoFecha) { dentro = dentro.replace(/\/\s*$/, ""); }
      var casamento = /^([A-Za-z_][\w:.-]*)([\s\S]*)$/.exec(dentro);
      if (!casamento) { throw new Error("tag invalida"); }
      var elemento = { nome: nomeLocal(casamento[1]),
        nomeCompleto: casamento[1], atributos: {}, partes: [] };
      var resto = casamento[2];
      var attrRe = /([A-Za-z_][\w:.-]*)\s*=\s*("[^"]*"|'[^']*')/g, m;
      var consumido = resto.replace(attrRe, function (trecho, nome, valor) {
        elemento.atributos[nomeLocal(nome)] =
          decodificarXml(valor.slice(1, -1));
        return " ";
      });
      if (consumido.trim()) { throw new Error("atributo invalido"); }
      elementos.push(elemento);
      if (pilha.length) {
        pilha[pilha.length - 1].partes.push(elemento);
      } else if (raiz) { throw new Error("raiz dupla"); }
      else { raiz = elemento; }
      if (!autoFecha) { pilha.push(elemento); }
    }
    if (pilha.length || !raiz) { throw new Error("xml incompleto"); }
    return { raiz: raiz, elementos: elementos };
  } catch (e) {
    return null;
  }
}
function textoDe(elemento) {
  return elemento.partes.map(function (parte) {
    return typeof parte === "string" ? parte : textoDe(parte);
  }).join("");
}
function campo(doc, nome) {
  for (var i = 0; i < doc.elementos.length; i++) {
    if (doc.elementos[i].nome === nome) {
      var t = textoDe(doc.elementos[i]).trim();
      return t || null;
    }
  }
  return null;
}
function temCampo(doc, nome) { return campo(doc, nome) !== null ||
  doc.elementos.some(function (e) { return e.nome === nome; }); }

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
  var versao = doc.raiz.atributos.versao || null;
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
