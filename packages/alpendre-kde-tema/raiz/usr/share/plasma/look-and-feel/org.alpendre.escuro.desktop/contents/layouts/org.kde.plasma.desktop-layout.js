// Alpendre OS: painel padrão dos Global Themes Alpendre Claro e Alpendre Escuro (primeiro login de cada usuário).
// Menu Kickoff, apps fixados, bandeja e relógio. Painel translúcido, sem sombra.
var painel = new Panel;
painel.location = "bottom";
painel.height = 2 * Math.ceil(gridUnit * 2.5 / 2);
painel.opacity = "translucent";
painel.floating = true;   // painel flutuante (as janelas maximizadas deixam espaço, então ele não "desgruda")
var menu = painel.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "alpendre-iniciar"); // porta do Alpendre
var tarefas = painel.addWidget("org.kde.plasma.icontasks");
tarefas.currentConfigGroup = ["General"];
// Firefox já vem no sistema; Brave, Chrome e Sublime Text só aparecem se estiverem instalados (são opcionais)
var fixados = ["org.kde.dolphin", "firefox"];
["brave-browser", "google-chrome", "sublime_text"].forEach(function (app) { if (applicationExists(app)) fixados.push(app); });
fixados = fixados.concat(["systemsettings", "org.kde.konsole"]);
tarefas.writeConfig("launchers", fixados.map(function (app) { return "applications:" + app + ".desktop"; }));
painel.addWidget("org.kde.plasma.marginsseparator");
painel.addWidget("org.kde.plasma.systemtray");
painel.addWidget("org.kde.plasma.digitalclock");
painel.addWidget("org.kde.plasma.showdesktop");

// Área de trabalho: papel de parede "Biblioteca mágica (noite)" e etiqueta do computador
var mesa = desktops()[0];
mesa.wallpaperPlugin = "org.kde.image";
mesa.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
mesa.writeConfig("Image", "file:///usr/share/wallpapers/AlpendreBibliotecanoite/");
