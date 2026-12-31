// Alpendre OS: janelas maximizadas no estilo do macOS.
// Quando a janela é maximizada, o script a "desmaximiza" e a coloca no tamanho da área útil
// menos um espaço (ESPACO px) em volta. Assim continuam os cantos redondos e a borda colorida,
// e o painel flutuante não encosta em nenhuma janela e continua flutuando.
// Maximizar de novo (botão, duplo clique no título, arrastar para cima) volta ao tamanho anterior.
// Janelas lado a lado (arrastadas para a borda / Meta+setas, ou nos blocos do Meta+T) também ganham
// o espaço: nas bordas da tela o espaço inteiro, entre duas janelas metade de cada lado.
// Quem faz isso é o próprio KWin: o script põe o espaço ("padding") nos blocos, então o espaço
// continua quando a pessoa arrasta a divisa entre duas janelas para redimensionar as duas juntas.
// O script só tira mais um pouco em baixo (ESPACO_BAIXO) das janelas que encostam no fundo, para não
// entrarem na área do painel flutuante (senão ele deixa de flutuar).

var ESPACO = readConfig("espaco", 12);
var ESPACO_BAIXO = readConfig("espacoBaixo", 18);   // um pouco mais em baixo, para não encostar no painel flutuante
var TOLERANCIA = 48;            // apps de terminal arredondam o tamanho para caber as letras
var estado = {};                // por janela: normal (tamanho antes), maximizada, lado a lado
var ocupado = false;
var DEPURAR = readConfig("depurar", false);  // mensagens no journal (journalctl --user | grep alpendre-espaco)
function log(t) { if (DEPURAR) print("alpendre-espaco: " + t); }
function txt(r) { return r.x + "," + r.y + " " + r.width + "x" + r.height; }

function chave(w) { return String(w.internalId); }

function ignorar(w) {
    return !w || !w.normalWindow || w.fullScreen || w.move || w.resize || !w.resizeable
        || ["plasmashell", "krunner", "ksmserver-logout-greeter"].indexOf(String(w.resourceClass)) >= 0;
}

function copia(r) { return { x: r.x, y: r.y, width: r.width, height: r.height }; }

function igual(a, b, tol) {
    // Posição quase exata; no tamanho aceita a folga (apps de terminal arredondam para caber as letras)
    var tolPos = Math.min(tol, 3);
    return Math.abs(a.x - b.x) <= tolPos && Math.abs(a.y - b.y) <= tolPos
        && Math.abs(a.width - b.width) <= tol && Math.abs(a.height - b.height) <= tol;
}

// Ocupa a área útil inteira? Com a tela em 125% ou 150%, a janela maximizada tem fração de pixel
// (1106,4) e a área útil vem arredondada (1106): a comparação exata falhava e o espaço não entrava.
function cheia(g, area) { return igual(g, area, 1); }

function comEspaco(area) {
    return { x: area.x + ESPACO, y: area.y + ESPACO,
             width: area.width - 2 * ESPACO, height: area.height - ESPACO - ESPACO_BAIXO };
}

function lados(g, area) {
    var meio = Math.round(ESPACO / 2);
    var esq = g.x <= area.x ? ESPACO : meio;
    var cima = g.y <= area.y ? ESPACO : meio;
    var dir = g.x + g.width >= area.x + area.width ? ESPACO : meio;
    var baixo = g.y + g.height >= area.y + area.height ? ESPACO_BAIXO : meio;
    return { x: g.x + esq, y: g.y + cima, width: g.width - esq - dir, height: g.height - cima - baixo };
}

function perto(a, b) { return Math.abs(a - b) <= 2; }

// ---- Blocos do KWin (lado a lado e Meta+T)
// Cada tela tem duas árvores de blocos: a do lado a lado (arrastar para a borda) e a do Meta+T.
// O espaço vai em todos os blocos das duas; blocos novos (divisões) também recebem.
function raiz(t) { while (t && t.parent) t = t.parent; return t; }
function comPadding(t) {
    if (!t) return;
    if (t.padding !== ESPACO) t.padding = ESPACO;
    var filhos = t.tiles || [];
    for (var i = 0; i < filhos.length; i++) comPadding(filhos[i]);
}
var raizesLigadas = [];
function prepararBlocos(t) {
    var r = raiz(t);
    if (!r) return;
    comPadding(r);
    if (raizesLigadas.indexOf(r) >= 0) return;
    raizesLigadas.push(r);
    if (r.childTilesChanged) r.childTilesChanged.connect(function () { comPadding(r); });
    if (r.layoutModified) r.layoutModified.connect(function () { comPadding(r); });
}
function prepararTelas() {
    if (!workspace.tilingForScreen) return;
    (workspace.screens || []).forEach(function (tela) {
        var tm = workspace.tilingForScreen(tela);
        if (!tm) return;
        prepararBlocos(tm.rootTile);
        if (tm.rootTileChanged && raizesLigadas.indexOf(tm) < 0) {
            raizesLigadas.push(tm);
            tm.rootTileChanged.connect(function () { prepararBlocos(tm.rootTile); });
        }
    });
}

// Janela num bloco: o lugar certo sai do próprio bloco (não da janela, que no Wayland só muda depois
// que o app responde): espaço inteiro nas bordas, metade entre janelas, ESPACO_BAIXO no fundo.
// Normalmente o KWin já deixou assim pelo padding e só falta o extra do fundo.
function encaixado(g, a) {
    // posição exata; tamanho igual ou um pouco menor (apps de terminal arredondam para caber as letras)
    return Math.abs(g.x - a.x) <= 2 && Math.abs(g.y - a.y) <= 2
        && g.width <= a.width + 2 && g.height <= a.height + 2
        && a.width - g.width <= TOLERANCIA && a.height - g.height <= TOLERANCIA;
}
function ajustarBloco(w, s, area) {
    var alvo = lados(copia(w.tile.absoluteGeometry), area);
    if (alvo.width < 120 || alvo.height < 60) return;
    s.normal = alvo;            // maximizar e voltar devolve a janela para este lugar
    if (encaixado(copia(w.frameGeometry), alvo)) { s.pendente = null; return; }
    // Já pediu este tamanho há pouco: espera o app responder (sem ficar em laço)
    if (s.pendente && igual(s.pendente, alvo, 0) && Date.now() - s.desde < 1500) return;
    aplicar(w, s, alvo, false);
}

// Lado a lado sem blocos (KWin sem a API de blocos para scripts): reconhece pelo tamanho
// (metade ou quarto da área útil, encostado nas bordas).
function ehLado(w, g, area) {
    if (w.quickTileMode !== undefined && w.quickTileMode !== 0) return true;
    var w2 = area.width / 2, h2 = area.height / 2;
    var larguraInteira = perto(g.width, area.width), alturaInteira = perto(g.height, area.height);
    if (larguraInteira && alturaInteira) return false;
    if (!(larguraInteira || perto(g.width, w2))) return false;
    if (!(alturaInteira || perto(g.height, h2))) return false;
    return (perto(g.x, area.x) || perto(g.x, area.x + w2)) && (perto(g.y, area.y) || perto(g.y, area.y + h2));
}

function aplicar(w, s, r, desmaximizar) {
    log("aplicar " + txt(r));
    s.pendente = r;            // até a janela chegar nesse tamanho, ignora os avisos repetidos do KWin
    s.espera = 0;
    s.desde = Date.now();
    ocupado = true;
    if (desmaximizar) w.setMaximize(false, false);
    w.frameGeometry = r;
    ocupado = false;
    // Apps X11 (Chrome, Electron...) chegam no tamanho na hora, e o aviso disso veio enquanto
    // "ocupado": sem isto, o pendente ficava esperando um aviso que não vem mais
    if (igual(copia(w.frameGeometry), r, TOLERANCIA)) s.pendente = null;
}

// O painel flutuante gruda na borda da tela quando qualquer janela, mesmo atrás de outra, entra na faixa
// dele. A área útil do KWin vai uns 16 px para dentro dessa faixa, e janelas comuns (não maximizadas)
// paravam ali. Devolve até onde a janela pode descer, ou null se não há painel flutuante embaixo.
function limiteDoPainel(w, area) {
    var fundo = area.y + area.height, limite = null, lista = workspace.windowList();
    for (var i = 0; i < lista.length; i++) {
        var d = lista[i], g = d.frameGeometry;
        if (!d.dock || d.output !== w.output || g.width < g.height) continue;
        if (g.y < fundo - 1 && g.y + g.height > fundo) limite = Math.floor(g.y) - 2;
    }
    return limite;
}
// Sobe (ou encurta) a janela que parou nessa faixa. Quem arrasta a janela para baixo do painel de
// propósito, passando da área útil, não é mexido.
function livrarPainel(w, s, encurtar) {
    var area = workspace.clientArea(KWin.MaximizeArea, w), limite = limiteDoPainel(w, area);
    if (limite === null) return;
    var g = copia(w.frameGeometry), sobra = g.y + g.height - limite;
    if (sobra <= 0.5 || g.y + g.height > area.y + area.height + 1) return;
    if (s.subiu && igual(s.subiu, g, 1)) return;      // o app não aceitou: não insiste
    s.subiu = g;
    if (!encurtar && g.y - sobra >= area.y) g = { x: g.x, y: g.y - sobra, width: g.width, height: g.height };
    else if (w.resizeable) g = { x: g.x, y: g.y, width: g.width, height: g.height - sobra };
    else return;
    log("livrar o painel " + txt(g));
    ocupado = true;
    w.frameGeometry = g;
    ocupado = false;
    s.normal = g;
}

// Roda fn daqui a ms milissegundos (os scripts do KWin não têm setTimeout, mas têm QTimer)
function depois(s, ms, fn) {
    var t = new QTimer();
    t.singleShot = true;
    t.interval = ms;
    t.timeout.connect(fn);
    s.timer = t;               // guarda a referência até disparar
    t.start();
}

// O KWin maximizou (botão, duplo clique, Meta+cima, arrastar para cima).
// Só age depois que o KWin termina de maximizar: o aviso chega no meio da operação, e desfazer
// a maximização ali fazia o KWin marcá-la de novo no fim (no Chrome, o segundo clique deixava
// a janela maximizada de verdade, sem espaço, em vez de voltar ao tamanho de antes).
function maximizou(w, s) {
    if (s.agendado) return;
    s.agendado = true;
    depois(s, 60, function () {
        s.agendado = false;
        s.timer = null;
        if (estado[chave(w)] !== s || ignorar(w)) return;
        var area = workspace.clientArea(KWin.MaximizeArea, w);
        if (!cheia(copia(w.frameGeometry), area)) return;   // já não está mais maximizada
        s.lado = false;
        if (s.maximizada && s.normal) {
            // Já estava "maximizada com espaço": o mesmo botão restaura o tamanho de antes
            s.maximizada = false;
            aplicar(w, s, s.normal, true);
        } else {
            s.maximizada = true;
            aplicar(w, s, comEspaco(area), true);
        }
    });
}

function mudou(w) {
    if (ocupado || ignorar(w)) return;
    var k = chave(w);
    var s = estado[k] || (estado[k] = { normal: null, maximizada: false, lado: false, vezes: 0, pendente: null, espera: 0, agendado: false, timer: null });
    var g = copia(w.frameGeometry);
    if (g.width < 120 || g.height < 60) return;
    var area = workspace.clientArea(KWin.MaximizeArea, w);
    log(w.resourceClass + " geo=" + txt(g) + " area=" + txt(area) + " max=" + s.maximizada
        + " lado=" + s.lado + " pendente=" + (s.pendente ? txt(s.pendente) : "-"));

    if (w.tile) {
        // Num bloco do KWin: o espaço é do KWin (inclusive ao arrastar a divisa entre janelas)
        prepararBlocos(w.tile);
        s.pendente = null;
        s.lado = true;
        s.maximizada = false;
        ajustarBloco(w, s, area);
        return;
    }

    if (s.pendente) {
        if (igual(g, s.pendente, TOLERANCIA)) { s.pendente = null; return; }
        if (++s.espera < 8 && Date.now() - s.desde < 1500) return;
        s.pendente = null;     // o KWin não chegou lá: segue a vida
    }

    if (cheia(g, area)) { maximizou(w, s); return; }
    if (ehLado(w, g, area)) {
        // Lado a lado: encaixa com espaço. Se o KWin insistir no tamanho do bloco,
        // desiste depois de 3 vezes (sem ficar em laço).
        if (s.lado && s.vezes >= 3) return;
        s.vezes = s.lado ? s.vezes + 1 : 1;
        s.lado = true;
        s.maximizada = false;
        aplicar(w, s, lados(g, area), false);
        return;
    }
    if (s.lado) { s.lado = false; s.vezes = 0; }   // saiu do lado a lado (ex.: Meta+baixo)
    if (s.maximizada) return;
    s.normal = g;
    livrarPainel(w, s, false);
}

function soltou(w) {
    // A pessoa terminou de arrastar ou redimensionar: o tamanho atual vira o "normal"
    var s = estado[chave(w)];
    if (!s || ignorar(w)) return;
    var area = workspace.clientArea(KWin.MaximizeArea, w);
    if (w.tile) { s.pendente = null; ajustarBloco(w, s, area); return; }   // redimensionou dentro do bloco
    if (ehLado(w, copia(w.frameGeometry), area)) return;
    s.pendente = null;
    s.maximizada = false;
    s.lado = false;
    var antes = s.normal;
    s.normal = copia(w.frameGeometry);
    s.subiu = null;
    livrarPainel(w, s, antes && Math.abs(antes.height - s.normal.height) > 1);
    log("soltou " + txt(s.normal));
}

// O painel mudou de tamanho, saiu ou voltou (aplicar o tema global com o layout refaz o painel): a área
// útil é outra, e as janelas que estavam com espaço são encaixadas de novo. O KWin não avisa os scripts
// dessa mudança; o aviso vem do próprio painel. Espera ele assentar antes de mexer.
var painel = {};
function painelMudou() {
    if (painel.timer) painel.timer.stop();
    depois(painel, 400, function () {
        painel.timer = null;
        workspace.windowList().forEach(function (w) {
            var s = estado[chave(w)];
            if (!s || ignorar(w)) return;
            if (w.tile) { mudou(w); return; }
            if (s.agendado) return;
            if (!s.maximizada) { livrarPainel(w, s, false); return; }
            var alvo = comEspaco(workspace.clientArea(KWin.MaximizeArea, w));
            if (!igual(copia(w.frameGeometry), alvo, 1)) aplicar(w, s, alvo, false);
        });
    });
}

function ligar(w) {
    if (w && w.dock) {
        w.frameGeometryChanged.connect(painelMudou);
        painelMudou();
        return;
    }
    if (!w || !w.normalWindow) return;
    w.frameGeometryChanged.connect(function () { mudou(w); });
    w.maximizedChanged.connect(function () { mudou(w); });
    if (w.quickTileModeChanged) w.quickTileModeChanged.connect(function () { mudou(w); });
    if (w.tileChanged) w.tileChanged.connect(function () { if (w.tile) prepararBlocos(w.tile); mudou(w); });
    if (w.interactiveMoveResizeFinished) w.interactiveMoveResizeFinished.connect(function () { soltou(w); });
    mudou(w);
}

log("carregado, espaco=" + ESPACO);
prepararTelas();
if (workspace.screensChanged) workspace.screensChanged.connect(prepararTelas);
workspace.windowList().forEach(ligar);
workspace.windowAdded.connect(ligar);
workspace.windowRemoved.connect(function (w) {
    delete estado[chave(w)];
    if (w.dock) painelMudou();
});
