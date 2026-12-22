<div align="center">

# Diaulos

**Vos agents de code IA se parlent, et se réveillent les uns les autres.**

Claude Code ⇄ OpenAI Codex ⇄ Google Antigravity (agy) ⇄ Mistral Vibe

[![Tests](https://github.com/Dr1mS/Diaulos/actions/workflows/tests.yml/badge.svg)](https://github.com/Dr1mS/Diaulos/actions/workflows/tests.yml) ![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue) ![Linux | Windows](https://img.shields.io/badge/platform-Linux%20%7C%20Windows-lightgrey) ![Cœur : bibliothèque standard seule](https://img.shields.io/badge/core-stdlib%20only-brightgreen) [![Licence : Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)

<img src="docs/images/demo.gif" alt="Enregistrement d'écran. Une demande dans Claude Code fait relire un fichier par Codex. La fenêtre Codex, inactive, se réveille, trouve deux bugs et répond. La réponse réveille Claude, qui corrige les deux et lance les tests." width="1000">

<sub>Une seule prise, en temps réel. Codex était inactif : le message le réveille, et sa réponse réveille Claude. (<a href="docs/images/demo.mp4">MP4</a>)</sub>

[Installer](#installer) · [Pourquoi Diaulos](#pourquoi-diaulos) · [Autres machines](#autres-machines) · [Sécurité](#sécurité) · [Fonctionnement](#fonctionnement) · [English](README.md)

</div>

## Installer

Dans Claude Code, sous Linux ou Windows, avec Python 3.8 ou plus récent :

```
/plugin install diaulos --marketplace Dr1mS/Diaulos
/diaulos:setup
```

La première commande relie vos sessions Claude Code. La seconde relie Codex, agy et Mistral Vibe, si vous les utilisez ; redémarrez-les ensuite. Puis demandez simplement, dans n'importe lequel :

> *Fais relire mon dernier commit par Codex, puis corrige ce qu'il trouve.*

Pas de Claude Code, ou une version plus ancienne ? Voir [Installation](#installation).

---

Claude Code tourne dans un terminal, Codex ou Gemini dans un autre. L'un écrit le code, l'autre devrait le relire, et c'est **vous** qui faites les copier-coller entre les deux, ou qui allez réveiller celui qui s'est arrêté.

**Diaulos vous sort de cette boucle.** N'importe quelle session peut écrire à n'importe quelle autre, et le message **réveille le destinataire même s'il est inactif**. Une conversation Codex, agy CLI ou Mistral Vibe reste joignable même terminal fermé, et une session d'une autre machine appairée l'est par sa passerelle. Chaque outil est réveillé par ses propres points d'extension : Claude Code par la boîte de réception de sa session ou par un canal MCP, Codex par `codex queue`, agy par son propre language server, Mistral Vibe par un plugin natif et un petit relais placé devant son serveur d'application. Aucun agent n'interroge sa boîte en boucle, et rien ne tape dans un terminal : de petits processus auxiliaires surveillent la boîte aux lettres et ne réveillent un agent que lorsqu'un message l'attend.

<sub>Lors d'un vrai test, quatre sessions se sont passé un message en boucle sans aucune intervention humaine : 36 s pour le tour complet, presque entièrement passées à faire réfléchir les modèles. Le pont lui-même n'ajoute que quelques secondes par étape : environ 4 s pour réveiller un agy inactif (il attend d'abord 3 s, pour qu'un agy occupé puisse prendre le message par ses hooks), environ 1 s pour Claude.</sub>

> *Aux Jeux grecs, le* diaulos *était la course aller-retour : on courait jusqu'au bout du stade, on faisait demi-tour, et on revenait. Ici, c'est le trajet d'un message d'un agent à l'autre, et retour.*

## Pourquoi Diaulos

|  | **Diaulos** | Boîtes aux lettres MCP | Orchestrateurs tmux | `SendMessage` de Claude Code | Équipes d'agents Claude Code |
|---|---|---|---|---|---|
| Réveille une session inactive | ✅ nativement (boîte de réception de Claude Code, `codex queue`, language server d'agy) | ❌ les agents doivent relever leur boîte | ⚠️ en tapant dans le terminal | ✅ | ✅ |
| Claude, Codex **et** Gemini | ✅ | ✅ | ⚠️ certains | ❌ Claude seulement | ❌ Claude seulement |
| Relie les sessions que vous avez déjà ouvertes | ✅ | ✅ | ❌ lance les siennes | ✅ | ❌ lance les siennes |
| Joint une conversation dont le terminal est fermé | ✅ Codex, agy CLI, vibe | ❌ | ❌ | — | — |
| Entre machines, chiffré de bout en bout | ✅ aucun port ouvert, sans SSH, sans compte | ⚠️ transport HTTP, pas de chiffrement de bout en bout intégré | ❌ | ⚠️ vos propres sessions, par Remote Control (connexion claude.ai) | ❌ |
| Windows | ✅ (fonctions Desktop : Linux seulement) | ✅ | WSL seulement | ✅ | ✅ |
| Dépendances | bibliothèque standard Python (+ `cryptography` entre machines) | un serveur MCP et sa base de données | tmux | intégré à Claude Code | intégré à Claude Code |

**Seulement Claude Code, et seulement vos propres sessions ? Vous n'avez peut-être pas besoin de Diaulos.** Claude Code sait maintenant [envoyer des messages d'une session à l'autre](https://code.claude.com/docs/en/cross-session-messaging) : Claude trouve vos sessions ouvertes, leur écrit avec `SendMessage`, et une session inactive reprend la main d'elle-même, sans rien installer. Diaulos sert à ce que cette fonction ne fait pas : Codex, agy et Mistral Vibe, même quand la conversation est fermée, vos propres programmes (`ext:<nom>`), et la machine d'une autre personne.

Une session n'est réveillée **que lorsqu'un message l'attend**, et les messages arrivés ensemble lui sont livrés en un seul tour. Lors des premiers essais (une petite tâche de code, trois agents, 22 décembre 2026), Diaulos, `SendMessage` (intégré à Claude Code) et une équipe d'agents de Claude Code ont coûté à peu près autant. Avec Sonnet 5.6, Diaulos a eu besoin de 4 réveils là où l'équipe d'agents en a eu 7 et 11 ; avec Haiku 5.5, dont les agents s'écrivent beaucoup plus, c'était 16 contre 18. Avec un ou deux essais par méthode, c'est un ordre de grandeur, pas une mesure de référence. L'[état de l'art](docs/ETAT-DE-L-ART.md) donne le protocole et les résultats, et compare Diaulos à 19 projets et protocoles.

<sub>Colonnes à jour en novembre 2026 ; `SendMessage` au 22 décembre 2026, Claude Code 2.1.355, d'après sa documentation. Boîtes aux lettres MCP : mcp_agent_mail, postal-mcp. Orchestrateurs tmux : swarmux, Tmux-Orchestrator, AgentMux. Détails et liens dans l'état de l'art.</sub>

## Fonctionnalités

- **D'un outil à l'autre** — Claude ⇄ Codex, Claude ⇄ agy, Codex ⇄ agy, ou deux sessions du même outil, autant de sessions que vous voulez, dans n'importe quel dossier.
- **Réveil à l'arrivée d'un message** — les sessions Claude Code, Codex et agy inactives reprennent la main d'elles-mêmes dès qu'un message arrive.
- **Même terminal fermé, on vous répond** — un message à une conversation agy CLI dont le terminal est fermé lance un tour avec `agy -p` ; Codex reprend une conversation fermée en arrière-plan ; une conversation Mistral Vibe fermée lance un tour en mode print (`vibe --prompt-file … --resume`), dans la même session.
- **Mistral Vibe** — une conversation vibe écrit et liste les sessions avec deux outils natifs, et une TUI vibe lancée par `vibe-diaulos` (ou par un simple `vibe` après `--shell`) prend un message d'elle-même quand elle est inactive, sans que personne tape. Voir [Mistral Vibe](#mistral-vibe).
- **Nouvelles sessions à la demande** — `agy:new-cli` / `agy:new` démarrent une nouvelle session agy, avec le message comme premier prompt.
- **Autres machines** — appairez deux ordinateurs une fois, puis `send remote:laptop/claude:review "…"`. Uniquement des connexions sortantes (HTTPS vers ntfy.sh par défaut), ChaCha20-Poly1305 de bout en bout, via ntfy.sh ou votre propre relais.
- **Des programmes comme pairs** — un script, un job de CI ou un bot rejoint le pont sous `ext:<nom>` et lit les réponses de l'agent.
- **Garde-fous par défaut** — les agents savent qu'un message d'un pair ne vaut jamais accord de l'utilisateur ; appairer des machines ou élargir l'accès distant exige une personne devant un terminal.
- **Bibliothèque standard seule** — Python 3.8+, rien à installer pour le cœur (`cryptography` seulement pour joindre d'autres machines), Linux et Windows, un seul script d'installation.
- **Voir passer les messages** — avec [Paros](https://github.com/Dr1mS/Paros), chaque session devient un petit personnage en pixels sur votre bureau, et chaque message vole de l'un à l'autre sous forme de lettre.

<div align="center">

![Un personnage Claude lance une lettre, un personnage agy en lit une, un autre réfléchit avec les petits personnages de ses sous-agents, un dernier fait signe pour une question](https://raw.githubusercontent.com/Dr1mS/Paros/main/docs/images/agy.png)

<sub>Des messages Diaulos, vus par <a href="https://github.com/Dr1mS/Paros">Paros</a>.</sub>

</div>

## À quoi ça sert

- **Un chef de projet et des exécutants.** Une session chef de projet confie des tâches à des sessions exécutantes, chacune dans son propre dépôt, et récupère leurs comptes rendus.
- **Un second avis.** Un modèle relit ce que l'autre a écrit. Lors d'un vrai test, agy a relu le code de ce projet et trouvé trois vrais bugs, tous corrigés depuis ([journal](docs/JOURNAL.md#4-relecture-croisée-autonome-14451449)).
- **Votre portable et un serveur.** Claude, sur votre portable, demande à une session agy d'un serveur de build de lancer les tests lents et de lui en rendre compte.
- **Deux développeurs, deux machines.** L'agent de chacun parle à celui de l'autre, dans les limites que chaque propriétaire a fixées.
- **De la CI à l'agent.** Un job en échec envoie son log à un agent et reçoit un diagnostic en retour.

## Sommaire

- [Installation](#installation) · [Démarrage rapide](#démarrage-rapide) · [Adresses et commandes](#adresses-et-commandes)
- [OpenAI Codex](#openai-codex) · [agy CLI et Antigravity Desktop](#agy-cli-et-antigravity-desktop) · [Mistral Vibe](#mistral-vibe) · [Autres machines](#autres-machines) · [Programmes et scripts](#programmes-et-scripts)
- [Sécurité](#sécurité) · [Dépannage](#dépannage) · [État et limites](#état-et-limites)
- [Fonctionnement](#fonctionnement) · [Développement](#développement)
- Et aussi : [Coulisses](docs/INTERNALS.md) (en anglais) · [Historique des versions](CHANGELOG.md) (en anglais) · [Journal de labo](docs/JOURNAL.md) · [État de l'art](docs/ETAT-DE-L-ART.md)

## Installation

### Dans Claude Code

`/plugin install diaulos --marketplace Dr1mS/Diaulos` demande Claude Code 2.1.275 ou plus récent. Avant, il faut deux commandes : `/plugin marketplace add Dr1mS/Diaulos`, puis `/plugin install diaulos@diaulos`.

- **Avec le plugin seul,** vos sessions Claude Code s'écrivent entre elles, et peuvent écrire à Codex. Pour répondre, Codex, agy et vibe ont besoin de leur propre partie : `/diaulos:setup` vous dit ce qu'il change, demande votre accord, puis lance l'installeur ci-dessous.
- **Au premier message,** Claude Code demande si Claude peut utiliser `send`. `/diaulos:setup` l'autorise aussi une fois pour toutes.
- **Mise à jour :** `/plugin marketplace update diaulos`, puis de nouveau `/diaulos:setup`, et redémarrez vos sessions.
- **Déjà installé avec le script ci-dessous ?** Gardez l'un des deux. Si les deux sont là, le plugin se tait et c'est l'installation du script qui sert.

### Avec l'installeur

Il relie les mêmes agents, sans le plugin. Prérequis : Linux ou Windows 10/11, Python 3.8 ou plus récent, et les agents que vous voulez relier : Claude Code, la CLI Codex (0.149.0 ou plus récente), la CLI agy ou Antigravity Desktop, Mistral Vibe 3 ou plus récent (`mistral-vibe` ; la partie vibe n'est essayée que sous Linux ; rien d'elle n'a encore tourné sous Windows).

```bash
git clone https://github.com/Dr1mS/Diaulos && cd Diaulos
./install.sh --shell                     # Linux
```

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Shell    # Windows, depuis PowerShell
```

Sous Linux avec Antigravity Desktop, ajoutez `--auto-relay` (expérimental : voir [Antigravity Desktop](#antigravity-desktop)). Pour écrire à d'autres machines, lancez aussi `python3 -m pip install cryptography`.

Ensuite :

1. **Relancez vos sessions agy, Codex et vibe.** agy ne charge ses hooks, Codex ses outils et vibe ses plugins qu'au démarrage. Avec `--shell`, un simple `vibe` dans un nouveau terminal s'ouvre avec le relais de Diaulos ; sans, lancez vibe avec `~/.agent-bridge/vibe-diaulos`.
2. **Ouvrez un nouveau terminal pour Claude Code.** À partir de Claude Code 2.1.224, ou 2.1.234 sous Windows, une session reçoit ses messages quelle que soit la façon dont elle a été lancée. Avec `--shell` / `-Shell`, un simple `claude` démarre aussi avec le canal du pont, gardé en secours ; Claude Code affiche pour ce canal un écran de confirmation à chaque lancement.

**Codex installé, ou Mistral Vibe installée ou mise à jour, après Diaulos ?** Relancez l'installeur : il saute Codex quand il ne trouve ni `codex` ni `~/.codex`, et vibe quand il ne trouve ni `vibe` ni `~/.vibe`, et en dessous de vibe 3 il dit « Diaulos needs Mistral Vibe 3 or later ».

**Mise à jour :** `git pull`, puis relancez l'installeur avec les mêmes options, et redémarrez vos sessions. Une session lancée avant la mise à jour garde l'ancien code ; `list` signale une telle session Claude par `old bridge code`.

**Désinstallation :** `./uninstall.sh` (`.\uninstall.ps1` sous Windows) ; ajoutez `--purge` (`-Purge`) pour supprimer aussi les boîtes aux lettres et les clés des machines appairées. Si vous avez créé une unité systemd ou une tâche planifiée pour la passerelle, supprimez-la aussi.

## Démarrage rapide

Inutile de taper des commandes : chaque agent connaît sa propre adresse et sait comment joindre les autres. agy l'apprend au démarrage par son hook ; Claude Code reçoit les outils `send` et `list_agents` du serveur MCP `agent-bridge` ; Codex et Mistral Vibe reçoivent les deux mêmes outils d'un serveur MCP `diaulos`. Demandez simplement :

- dans Claude Code : *« envoie ce diff à agy pour relecture »* ;
- dans Codex : *« demande à la session Claude ce qu'elle a changé dans l'API »* ;
- dans agy : *« demande à la session Claude de vérifier les tests »* ;
- dans vibe : *« demande à la session Claude de relire ça »*.

La même chose à la main, depuis un shell :

```bash
python3 ~/.agent-bridge/bridge.py list
#  agy:52620e0d-…  "revue api"  /home/moi/projets/api  relay pid 225225: wakes on message
#  agy:e9439252-…  "web"  /home/moi/projets/web  agy CLI, no process: wakes with agy -p
#  claude:review  /home/moi/projets/api  Claude Code inbox: wakes on message
#  codex:9da5ac22b4e6  "Corriger le test de connexion"  /home/moi/projets/web  Codex: wakes on message
#  vibe:8d1107699082  "docs"  /home/moi/projets/web  TUI: wakes on message

python3 ~/.agent-bridge/bridge.py send agy@web "Tu peux vérifier la modification d'API que je viens de faire ?"
```

Le destinataire répond à l'adresse `from` du message qu'il a reçu.

> **Windows :** Windows PowerShell ne développe pas `~` dans les arguments passés aux programmes. Écrivez `python3 $HOME\.agent-bridge\bridge.py …`. Rien de particulier côté agents : ils reçoivent le chemin absolu.

## Adresses et commandes

| Adresse | Destinataire |
|---|---|
| `claude:<nom de session>` | Une session Claude Code interactive (2.1.224, ou 2.1.234 sous Windows, ou toute version lancée avec le canal). Elle suit `/rename`, et les majuscules ne comptent pas. |
| `claude` | La seule autre session Claude ; si aucune n'est listée, la boîte commune lue par `watch claude` |
| `agy:<conversationId>`, `agy:<début de l'id>` | Une conversation agy (CLI ou Desktop) |
| `agy:<titre>` | Une conversation agy par son titre (`/rename`, ou celui que lui donne agy) ; refusé si deux le partagent |
| `agy@<partie de son dossier>` | La conversation agy dont le dossier contient ce texte : la seule active, sinon la seule listée |
| `agy` | La seule autre session agy active : un agy CLI qui tourne, ou une conversation chargée par sa fenêtre Desktop |
| `agy:new`, `agy:new@<titre>` | Une nouvelle conversation Antigravity Desktop, avec le message comme premier prompt (Linux) |
| `agy:new-cli`, `agy:new-cli@<nom>` | Une nouvelle conversation agy CLI, avec le message comme premier prompt |
| `codex:<id>`, `codex:<nom>` | Une conversation OpenAI Codex : les 12 derniers chiffres hexadécimaux de son identifiant (un préfixe marche), ou le nom que Codex affiche |
| `vibe:<id>` | Une conversation Mistral Vibe : les 12 derniers chiffres hexadécimaux de son identifiant de session. Ils restent les mêmes après `/compact` ; `/clear` ouvre une nouvelle conversation avec un nouvel identifiant, et l'ancienne devient une conversation fermée. Un préfixe marche quand une seule conversation correspond |
| `vibe:<nom>` | Une conversation vibe renommée avec `/rename` (les majuscules comptent) |
| `vibe@<partie-de-son-dossier>` | La conversation vibe dont le dossier contient ce texte : la seule ouverte dans une TUI, sinon la seule listée |
| `vibe` | La seule conversation vibe ouverte dans une TUI |
| `vibe:new`, `vibe:new@<nom>` | Une nouvelle conversation vibe lancée en arrière-plan en mode print (`vibe --prompt-file … --workdir`), avec le message comme première demande |
| `ext:<nom>` | Un programme branché avec `watch ext:<nom>` |
| `remote:<machine>/<adresse>` | Une session d'une machine appairée, par ex. `remote:laptop/claude:review` |

`bridge.py` désigne `~/.agent-bridge/bridge.py`. Les outils MCP de Claude Code prennent les mêmes adresses et les mêmes options. Le `send` de vibe prend les mêmes adresses, et `workspace` pour `agy:new`, `agy:new-cli` et `vibe:new`. La réponse de `send` donne l'adresse trouvée, pas celle que vous avez tapée : `send vibe:docs …` répond `sent <id> … to vibe:8d1107699082`, puis, entre parenthèses, où le message attend et ce qui réveille le destinataire, par ex. `(in its inbox; MCP channel: wakes on message)`. Cela ne dit pas que le message a été lu : seule une réponse le prouve. `list` montre quel nom va avec quel id.

| Commande | Effet |
|---|---|
| `bridge.py list [--days N \| --all]` | Les sessions actives, et la façon dont chacune est réveillée. Conversations agy, Codex et vibe des 7 derniers jours, des N derniers jours, ou de tout âge |
| `bridge.py send <dest> <texte…> [--workspace <dossier>] [--from <adresse>]` | Envoie un message ; `-` comme texte le lit sur l'entrée standard. Les options doivent venir en dernier : ailleurs, elles font partie du texte |
| `--workspace <dossier>` | Avec `agy:new` / `agy:new-cli` / `vibe:new` : où travaille la nouvelle session (pour `agy:new`, aussi le nom d'un workspace Desktop) |
| `--from <adresse>` | Adresse de l'expéditeur, pour un programme ou un script : `ext:<nom>` (agy la remplit lui-même). Un nom libre comme `ci` est refusé : écrivez `ext:ci`. Vers une autre machine, seulement une adresse `ext:` |
| `bridge.py watch <adresse> [--json]` | Affiche chaque nouveau message pour cette adresse, sans fin |
| `bridge.py recv <adresse> [--json]` | Affiche et archive une fois les messages en attente |
| `bridge.py ensure-relay` | Depuis un shell agy : lance le relais qui réveille cet agy (un rappel le demande à agy) |
| `bridge.py agy-relay --probe "<texte>"` / `--inspect` | Depuis un shell agy : un envoi de test / les réglages de modèle de la conversation |
| `bridge.py remote <commande>` | Appairer des machines et faire tourner la passerelle : voir [Autres machines](#autres-machines) |

## OpenAI Codex

Une conversation Codex reçoit les messages que sa fenêtre soit inactive, au travail ou fermée, et répond avec deux outils, `send` et `list_agents`.

| | Ce que devient un message |
|---|---|
| Fenêtre ouverte, inactive | Il lance un tour de lui-même |
| Fenêtre ouverte, au travail | Il lance le tour suivant, juste après celui-ci |
| Fenêtre fermée | Codex reprend la même conversation en arrière-plan et fait un tour ; `codex resume` le montre ensuite |

- **Fonctionnement.** Diaulos confie le message à la commande de Codex lui-même, `codex queue` (Codex 0.149.0 ou plus récent). Si le serveur local de Codex ne tourne pas, Diaulos le démarre (`codex app-server daemon start`), pour qu'une conversation fermée puisse être réveillée.
- **Ce qu'ajoute l'installeur :** un bloc balisé dans `~/.codex/config.toml` (`$CODEX_HOME` s'il est défini), après une sauvegarde. Il déclare le serveur MCP `diaulos`, dont les deux outils tournent sans demander. Il s'arrête sans rien écrire si ce fichier a déjà un serveur MCP nommé `diaulos`.
- **Codex affiche le message comme s'il venait de vous**, car `codex queue` ne connaît pas d'autre sorte de message. Le texte est donc placé dans un bloc `<agent-bridge from="…" note="…">` qui dit qui l'envoie, et que ce n'est pas vous.
- **Permissions.** Une conversation réveillée garde son bac à sable et ses réglages d'autorisation. Fermée, et priée d'écrire hors de son dossier, elle a refusé et l'a dit, sans attendre d'accord.
- **Une nouvelle conversation est joignable après son premier message :** Codex ne la crée qu'à ce moment-là. Les tours de `codex exec` ne sont listés qu'avec `--all`.
- **L'application de bureau** n'a pas encore été essayée. Ses conversations sont listées, mais il faut installer la commande `codex` (`npm install -g @openai/codex`) pour joindre une conversation, quelle qu'elle soit.

## agy CLI et Antigravity Desktop

| | agy CLI | Antigravity Desktop |
|---|---|---|
| Ouverte, après son premier message | joignable une fois qu'agy a lancé `ensure-relay` (un rappel le lui demande) | joignable dès que la fenêtre a un relais |
| Ouverte, avant tout message | pas joignable : la conversation n'existe pas encore | pas joignable non plus ; les autres conversations de la fenêtre le sont, avec `--auto-relay` |
| Terminal ou onglet fermé | joignable : chaque lot de messages lance un tour avec `agy -p --conversation <id>` | joignable : la livraison la charge depuis le disque |
| Listées | conversations des 7 derniers jours (`--days N` / `--all` pour les plus anciennes) ; tout âge par id ou titre exact | pareil |
| Nouvelle session depuis un autre agent | `agy:new-cli`, `agy:new-cli@<nom>` | `agy:new`, `agy:new@<titre>` (Linux) |

### agy CLI

Quand le terminal d'une conversation agy CLI est fermé, `list` l'affiche avec `agy CLI, no process: wakes with agy -p`, et un message vers elle lance un tour dans son dossier, avec vos réglages agy habituels. Si vous la rouvrez avec `agy --conversation <id>`, ses hooks et son relais prennent le relais.

```bash
python3 ~/.agent-bridge/bridge.py send agy:new-cli@builder "Compile le projet et envoie les erreurs à claude:api" --workspace ~/projets/api
# après son premier tour, le pont vous envoie son adresse ; elle est aussi joignable comme agy:builder
```

- Ces tours suivent vos permissions agy. Avec `toolPermission: always-proceed`, ils se déroulent seuls ; avec un réglage qui demande avant certains outils, un tour qui en a besoin attend 30 min, puis échoue. Diaulos ne passe jamais `--dangerously-skip-permissions`.
- Choisissez comme dossier l'un des workspaces de confiance d'agy (`trustedWorkspaces` dans `~/.gemini/antigravity-cli/settings.json`).
- Chaque tour lance un nouveau processus `agy` : comptez environ 10 s avant que le modèle commence à réfléchir. `agy -p` n'accepte pas de message de plus de 100 000 caractères : un tel message n'est pas livré à une conversation agy CLI fermée (voir son `cli-<id>.log`).

### Antigravity Desktop

Desktop fait tourner toutes les conversations d'une fenêtre dans un seul language server. Un seul relais par fenêtre sert donc toutes ses conversations : celles de ses onglets, ouverts ou fermés, et celles des 7 derniers jours.

```bash
python3 ~/.agent-bridge/bridge.py send agy:new@testeur "Lance les tests et envoie les échecs à claude:api" --workspace ~/projets/api
```

`--workspace` prend un dossier ou le nom d'un workspace Desktop ; Desktop range la conversation dans ce workspace.

**Relais automatique (Linux, expérimental, désactivé par défaut).** Avec `./install.sh --auto-relay`, une fenêtre Desktop n'a plus besoin d'`ensure-relay` : dès qu'un agent liste les sessions agy ou écrit à l'une d'elles, Diaulos lance lui-même le relais de la fenêtre, avec le jeton qu'il lit sur la ligne de commande du language server. Sans cette option, un seul `ensure-relay` par lancement de la fenêtre suffit, depuis n'importe laquelle de ses conversations. Elle est désactivée par défaut pour deux raisons : elle lit un secret en dehors du chemin documenté par agy (sans ouvrir d'accès nouveau : le relais détient ce même jeton, et tout processus local peut lire cette ligne de commande), et une mise à jour d'Antigravity peut déplacer ce jeton. Relancez `./install.sh` sans l'option pour la désactiver.

## Mistral Vibe

Une conversation vibe peut écrire aux autres agents et les lister, et elle reçoit leurs messages que sa TUI soit inactive, au travail ou fermée. Il faut Mistral Vibe 3 (essayé avec 3.1.2) ; vibe 2.20 n'est plus prise en charge. Essayé sous Linux seulement ; la partie vibe n'a pas été essayée sous Windows.

L'installeur copie un plugin vibe dans `~/.vibe/plugins/diaulos/` (`$VIBE_HOME/plugins/` s'il est défini) : un serveur MCP `diaulos` avec les outils `send` et `list_agents`, deux hooks (`session_start` donne son adresse à la conversation, `pre_agent` ajoute les messages en attente à votre prochaine demande) et un skill. Il ajoute un bloc balisé à `~/.vibe/config.toml`, après une sauvegarde, pour que les deux outils tournent sans demander d'autorisation, et s'arrête sans rien écrire si ce fichier déclare déjà un serveur MCP nommé `diaulos`. Il écrit aussi la commande `~/.agent-bridge/vibe-diaulos`, qui ouvre la TUI de vibe avec un petit relais de Diaulos entre la TUI et le serveur d'application de vibe : c'est ce relais qui permet à un message de réveiller une TUI inactive. Avec `--shell`, une fonction `vibe()` le lance pour un simple `vibe` ; `-p`, `mcp`, `config`, `update`, `--version`, `--help` et les autres usages hors TUI vont au vrai `vibe` sans changement, `command vibe` (`vibe.exe` sous PowerShell) contourne la fonction, et `AGENT_BRIDGE_VIBE_RELAY=0` la coupe pour un shell.

| | Ce que devient un message |
|---|---|
| TUI lancée par `vibe-diaulos`, inactive | Il lance un tour de lui-même. Le relais regarde la boîte toutes les 0,5 s et envoie le message dès qu'il le trouve. La TUI affiche l'expéditeur et le texte au-dessus de la réponse (`list` : `TUI: wakes on message`). C'est vrai aussi avant votre première demande |
| TUI lancée par `vibe-diaulos`, au travail | Il rejoint le tour en cours : vibe l'ajoute à ce tour et le modèle y répond, sans attendre la fin du tour et sans en lancer un nouveau |
| TUI lancée par le vrai `vibe` (sans relais) | Il attend votre prochaine demande, qui l'emporte (`TUI: no relay, delivers at next message`) |
| Relais qui a cessé de réveiller après 3 échecs de suite | Il attend votre prochaine demande (`TUI: relay stopped waking (3 failures), delivers at next message`) |
| Fermée | Diaulos rouvre la même session en arrière-plan en mode print, `vibe --prompt-file … --resume` (processus `vibe-run`), fait un tour par lot de messages, puis s'arrête (`closed: wakes in print mode (vibe --prompt-file)`). `vibe --resume <identifiant de session>` montre ensuite ce tour |
| Fermée, `vibe` introuvable | Il attend que vous ouvriez la conversation dans une TUI (`closed: waits until reopened (no vibe command)`) |
| TUI ou relais tué au milieu d'une livraison | Le message retourne dans la boîte, sauf si la session le contient déjà : il n'est pas livré deux fois |

```bash
python3 ~/.agent-bridge/bridge.py send vibe:new@docs "Écris l'entrée du changelog du dernier commit" --workspace ~/projets/web
# le pont vous envoie vibe:<id> ; la conversation est aussi joignable en vibe:docs, et s'ouvre avec vibe-diaulos --resume <identifiant de session>
```

- **Les tours en arrière-plan sont plafonnés** par les options de vibe elle-même, `--max-turns` (20) et `--max-price` (0,50 $), par lancement en arrière-plan. Ce n'est pas un budget total : chaque nouveau lancement repart de zéro, un aller-retour entre deux agents n'est pas plafonné, et quand un lancement traite plusieurs lots, ils se partagent son plafond. Les deux se changent dans `~/.agent-bridge/state/vibe-limits.json`, par exemple `{"max_turns": 10, "max_price": 0.20}`. Une TUI que vous lancez vous-même n'a pas de plafond posé par Diaulos.
- **Un tour en arrière-plan ne peut rien vous demander.** vibe en mode print ne lance que les outils autorisés sans demande : un outil qui demande une autorisation échoue dans ce tour. Les outils du pont n'en demandent jamais.
- **Un tour arrêté par une limite** est signalé à l'expéditeur, et le texte du message suivant dit que le tour précédent a été coupé, pour que vibe ne le finisse pas pour quelqu'un d'autre.
- **Pas de relance en boucle.** Chaque message livré se termine par `If send answers with an error, do not call it again`, et `send` cesse d'appeler une adresse qui a échoué deux fois.
- **Journaux :** `~/.agent-bridge/state/vibe-mcp.log` (les outils dans vibe), `vibe-hook.log` (les hooks), `vibe-relay.log` (le relais : méthodes, identifiants et tailles seulement, jamais le texte d'un message ; `AGENT_BRIDGE_VIBE_RELAY_LOG=0` le coupe), `vibe-<id>.log` (`vibe-run`), `vibe-new.log`.

## Autres machines

Des sessions qui tournent sur **des machines différentes** peuvent aussi se parler : sur un autre réseau, et même sur l'ordinateur d'une autre personne, avec d'autres comptes Claude ou Google. Les deux machines n'ouvrent que des connexions sortantes vers un relais (en HTTPS vers ntfy.sh par défaut, ou le vôtre), et le relais ne voit jamais le contenu d'un message.

<p align="center"><img src="docs/images/remote.svg" alt="Deux machines sur deux réseaux : chaque passerelle envoie des trames chiffrées en HTTPS sortant à un relais qui ne voit aucun contenu" width="900"></p>

**1. Installez `cryptography` sur les deux machines** (`python3 -m pip install cryptography`).

**2. Appairez les deux machines, une fois, dans un vrai terminal sur chacune.** Un agent ne peut pas le faire, et c'est voulu : ces commandes refusent de tourner sans terminal (dans Claude Code, une commande `!` ne compte pas).

```bash
python3 ~/.agent-bridge/bridge.py remote invite laptop     # sur la machine A : affiche un code à usage unique, valable 15 min
python3 ~/.agent-bridge/bridge.py remote join desktop      # sur la machine B : demande le code, sans l'afficher
```

Transmettez le code par un canal de confiance, jamais par un agent. Les deux terminaux affichent ensuite un code à 6 chiffres : comparez-les, et confirmez des deux côtés. Chaque côté choisit ensuite lesquelles de ses propres sessions l'autre machine peut contacter en premier, par exemple `claude:*` ou `claude:review` (vide : aucune). La passerelle qui transporte les messages démarre alors sur les deux machines.

**3. Les agents font le reste.** Le skill `diaulos-remote` explique à Claude comment s'y prendre. Une session de l'autre machine a pour adresse `remote:<machine>/<adresse>` : `send remote:laptop/claude:review "..."`. Une session qui a écrit la première reçoit les réponses ; `list` affiche les sessions que l'autre machine annonce comme joignables.

| Commande | Qui | Ce qu'elle fait |
|---|---|---|
| `remote invite <nom> [--relay URL]`, `remote join <nom>` | vous | appairer deux machines |
| `remote allow <nom> <motif>` | vous | laisser `<nom>` écrire en premier à vos sessions qui correspondent à `<motif>` |
| `remote relay-server [--host H] [--port P] [--trusted-proxy ADRESSE]` | vous | héberger votre propre relais au lieu de ntfy.sh |
| `remote status`, `remote start`, `remote stop` | tout le monde | la passerelle |
| `remote deny <nom> <motif>`, `remote unpair <nom>` | tout le monde | restreindre l'accès, oublier une machine et sa clé |

**La passerelle** ne survit ni à une déconnexion ni à un redémarrage. Elle repart d'elle-même au lancement d'une session agy (Linux), au lancement d'une session Claude Code qui reçoit les messages, et au premier envoi. Une machine qui ne fait que répondre, comme un serveur, doit la lancer à l'ouverture de session. Sous Linux, avec une unité systemd utilisateur (`remote gateway` prend la relève d'une passerelle qui tourne déjà) :

```ini
# ~/.config/systemd/user/diaulos-gateway.service, puis : systemctl --user enable --now diaulos-gateway
[Unit]
Description=Diaulos remote gateway
[Service]
ExecStart=/usr/bin/python3 %h/.agent-bridge/bridge.py remote gateway
Restart=on-failure
[Install]
WantedBy=default.target
```

Sous Windows, créez dans le Planificateur de tâches une tâche « À l'ouverture de session » qui lance `<chemin complet de python.exe> <votre dossier personnel>\.agent-bridge\bridge.py remote start` : elle démarre la passerelle en arrière-plan, puis se termine.

**Limites.** ntfy.sh accepte environ 250 messages par jour et par adresse IP, et les garde 12 heures : une machine éteinte plus longtemps perd les plus anciens. Un message consomme un message relais par tranche de 2,9 Ko de texte encodé (l'UTF-8 et les échappements JSON comptent), et fait au plus 64 Kio ; les listes de sessions joignables (au plus toutes les 30 min) et les avis comptent aussi. Pour un usage plus intense, hébergez un relais avec `remote relay-server` derrière un proxy inverse HTTPS : avec nginx, réglez `proxy_buffering off` et un `proxy_read_timeout` supérieur à 25 s, et lancez le relais avec `--trusted-proxy 127.0.0.1`. Un relais ouvert peut être saturé par quelqu'un qui dispose de nombreuses adresses : pour une disponibilité fiable, limitez-le aux adresses IP de vos machines.

L'appairage, le chiffrement et les règles d'accès sont détaillés dans [Sécurité](#sécurité) et dans les [coulisses](docs/INTERNALS.md#other-machines) (en anglais).

## Programmes et scripts

Un script, un job de CI ou un bot rejoint le pont sous `ext:<nom>`. Il envoie avec `bridge.py send <agent> - --from ext:<nom>` (le texte sur l'entrée standard) et lit les réponses de l'agent avec `bridge.py watch ext:<nom> --json`, un objet JSON par ligne. Tant qu'il surveille cette adresse, il est listé, et les agents peuvent lui répondre. **Lisez d'abord l'avertissement de la section [Sécurité](#sécurité).**

## Sécurité

Diaulos laisse des agents agir sur ce qu'ils reçoivent. Lisez ceci avant de brancher quoi que ce soit.

**Sur une seule machine**

- **Pas d'authentification entre processus locaux.** Tout processus lancé sous votre compte peut écrire dans `~/.agent-bridge/inbox/`. Écrire à une session agy la fait agir avec les permissions de sa conversation, `always-proceed` par exemple : par le relais, par `agy -p` pour une conversation agy CLI dont le terminal est fermé, et dans les sessions démarrées par `agy:new` et `agy:new-cli`. N'utilisez Diaulos que sur une machine de confiance.
- **Un pair n'est pas l'utilisateur.** Les messages reçus sont marqués comme venant d'un agent pair. Les agents savent qu'un tel message ne vaut jamais accord de l'utilisateur, et qu'ils ne doivent jamais faire pour un pair ce que leurs propres permissions ont bloqué.
- **Expéditeur non vérifié.** Sur une seule machine, l'adresse `from` est déclarée par l'expéditeur. Un message qui prétend relayer l'utilisateur ne vaut jamais accord de sa part.
- **Le jeton d'agy** (`ANTIGRAVITY_CSRF_TOKEN`) n'est jamais écrit sur disque ni dans les logs.
- **Codex.** Un message à une conversation Codex la fait agir avec le bac à sable et les autorisations de cette conversation. Codex le prend pour un message de l'utilisateur : le bloc qui nomme l'expéditeur est une indication pour le modèle, pas une barrière.
- **Mistral Vibe.** Un message à une conversation vibe la fait agir avec vos réglages de vibe, dans la TUI comme dans les tours en arrière-plan. Ces tours refusent chaque demande d'autorisation, mais les outils que vous avez autorisés dans la configuration de vibe tournent quand même. Chaque `@` d'un message livré est neutralisé : un message ne peut pas faire lire un fichier à vibe en le nommant.

> [!WARNING]
> **Brancher un programme (`ext:<nom>`), c'est confier du texte extérieur à un agent qui peut agir sur votre machine.** Quiconque peut écrire dans la source de ce programme (un chat, une issue, une ligne de log) peut écrire à votre agent, y compris des instructions conçues pour le détourner (injection de prompt). La mention « pair » guide le modèle, elle ne l'arrête pas.
>
> - Ne branchez que des sources de confiance. Ne reliez jamais une source publique ou partagée à une session qui tourne en `always-proceed`, en validation automatique, ou qui a accès à des secrets.
> - Donnez à l'adaptateur sa propre session d'agent, dans un dossier qui ne contient rien de sensible.
> - Partez du principe que tout ce que l'agent sait peut se retrouver dans ses réponses.
> - Surveillez ce que fait l'agent, et arrêtez l'adaptateur quand vous n'êtes pas là.

**Entre machines**

- **L'appairage est réservé aux personnes.** `invite`, `join`, `allow` et `relay-server` exigent un terminal, que les agents n'ont pas : un agent victime d'une injection de prompt ne peut donc ni appairer une machine ni ouvrir un accès. C'est un ralentisseur, pas un mur : un programme qui tourne déjà sous votre compte peut modifier `~/.agent-bridge/remote/` ou simuler un terminal.
- **Protocole d'appairage.** L'invitation contient un secret de 256 bits à usage unique, qui authentifie un échange de clés X25519 ; les deux personnes comparent un code à 6 chiffres dérivé du résultat. Si quelqu'un a copié le code et s'appaire à votre place, l'autre personne ne voit aucun code, ou un code différent : répondez non, et rien n'est enregistré.
- **Chiffrement.** Une clé racine par paire de machines, une clé et un sujet de relais par sens, chaque trame scellée avec ChaCha20-Poly1305 et complétée jusqu'à un multiple de 256 octets. Les trames modifiées, rejouées ou étrangères sont rejetées. Le relais (ntfy.sh, un tiers, sauf si vous hébergez le vôtre) voit les adresses IP des deux machines, les noms de sujets, les tailles et les heures, jamais le contenu.
- **Qui peut joindre quoi.** Une machine n'écrit en premier qu'aux sessions de sa liste d'autorisations ; les jokers ne couvrent jamais `agy:new` et `agy:new-cli`. Une session qui a écrit à une machine reçoit ses réponses pendant 24 heures, à cette adresse exacte. Aucun rebond vers une troisième machine, au plus 20 messages par minute et par machine, et un refus renvoie un avis fixe qui ne révèle rien de vos sessions.
- **La machine est authentifiée.** La passerelle écrit `from` sous la forme `remote:<machine>/<adresse>`, où `<machine>` est le nom que vous avez choisi, prouvé par sa clé. L'adresse après le `/` est déclarée par l'autre machine.
- **Les expéditeurs locaux, eux, ne le sont toujours pas.** Tout processus local peut écrire à une machine au nom d'une session locale active, et permettre ainsi à l'autre machine de lui répondre. L'appairage vous protège de l'autre machine, pas de vos propres agents.
- **Autoriser `agy:new-cli` ou `agy:new` revient à donner un shell à l'autre machine**, avec les permissions d'agy. Ne les autorisez que pour une machine à laquelle vous faites confiance comme à vous-même.
- **Un agent distant peut appartenir à une autre personne.** Tout l'avertissement ci-dessus s'applique. N'autorisez que les sessions qui en ont besoin, jamais une session en `always-proceed` ou qui a accès à des secrets. Les agents ont pour consigne de ne jamais envoyer de secrets à une autre machine, mais c'est une règle pour le modèle, pas une barrière.
- **Les clés** sont dans `~/.agent-bridge/remote/peers/`, lisibles par votre compte seulement (sous Windows, gardez `AGENT_BRIDGE_HOME` dans votre dossier de profil). `remote unpair` les supprime.

## Dépannage

| Symptôme | Vérification |
|---|---|
| Pas d'écran de confirmation du canal au lancement de `claude` | Ouvrez un nouveau terminal après l'installation, et vérifiez que vous avez utilisé `--shell` / `-Shell`. |
| L'écran de démarrage de Claude Code affiche `server:agent-bridge · no MCP server configured with that name` | Vu quand le serveur est donné par `--mcp-config` au lieu de la configuration de l'installeur (niveau utilisateur). Ce message vient de Claude Code. Si les messages arrivent, ou si `bridge.py list` montre la session avec `MCP channel`, le canal marche : ignorez le message. |
| agy ne reçoit jamais rien | Relancez agy après l'installation. Les fichiers `~/.agent-bridge/state/last_<événement>_input.json` sont réécrits à chaque passage d'un hook. |
| `list` affiche une session agy avec `no relay` | Demandez à agy de lancer `bridge.py ensure-relay`, et lisez `~/.agent-bridge/state/relay-<conversationId>.log` (`auto-relay.log` avec `--auto-relay`). |
| Un message à une conversation agy CLI marquée `no process` reste sans réponse | Lisez `~/.agent-bridge/state/cli-<conversationId>.log` (`cli-new.log` pour `agy:new-cli`). |
| `agy:new: no Antigravity Desktop window with a running relay` | Ouvrez Desktop, puis listez les sessions agy (avec `--auto-relay`) ou lancez `ensure-relay` dans l'une de ses conversations. |
| Une session Claude n'apparaît pas | Sont listées : les sessions interactives à partir de Claude Code 2.1.224, ou 2.1.234 sous Windows, et les sessions lancées avec le canal. Ne le sont pas : `claude -p`, et une session dont les réglages retiennent ou refusent les messages des autres sessions (`crossSessionInbound`), sauf avec le canal. Pour celles-là, un `Monitor` sur `python3 -u ~/.agent-bridge/bridge.py watch claude` lit la boîte commune `claude`. |
| `not delivered ... kept in the inbox, retry in 10s` (log du relais) | Le language server d'agy est occupé ou momentanément injoignable ; le message est retenté automatiquement. |
| `'agy' matches 2 live agy peers` | Désignez-en une avec `agy@<dossier>`, `agy:<début de l'id>` ou `agy:<nom>`. |
| `list` montre des conversations Codex avec `no codex command` | La commande de Codex n'est pas dans le `PATH` : `npm install -g @openai/codex`, puis ouvrez un nouveau terminal. |
| Une conversation Codex n'a pas d'outil `send` | Relancez Codex après l'installation, et vérifiez que `codex mcp list` montre `diaulos`. Lisez `~/.agent-bridge/state/codex-mcp.log`. |
| `send` répond `kept by Codex; read when someone opens the conversation` | Codex n'a pas pu démarrer son serveur local : lancez `codex app-server daemon start` et lisez ce qu'il dit. Le message n'est pas perdu. |
| La TUI de vibe affiche « App server closed unexpectedly. Press Ctrl+C to exit. » | Le relais de Diaulos s'est arrêté. Votre conversation est enregistrée : appuyez sur Ctrl+C, puis lancez `vibe-diaulos --resume <identifiant de session>` (ou `vibe-diaulos -c`). Lisez `~/.agent-bridge/state/vibe-relay.log`. Les messages envoyés entre-temps attendent dans la boîte et sont livrés une fois la conversation fermée ou rouverte. |
| Un message à une conversation vibe fermée reste sans réponse | Lisez `~/.agent-bridge/state/vibe-<id>.log`. Après 3 essais ratés, l'expéditeur reçoit une note et le message est gardé en `.failed`. |
| vibe n'a pas d'outil `send` du serveur `diaulos` | Relancez vibe. Relancez l'installeur et lisez ce qu'il dit pour vibe : il s'arrête si `~/.vibe/config.toml` déclare déjà un serveur MCP nommé `diaulos` (renommez-le ou retirez-le). Un `.vibe/config.toml` de projet avec un serveur `diaulos` cache aussi le nôtre : vibe affiche alors son propre avertissement. Lisez `vibe-mcp.log`. |
| `list` montre une TUI vibe avec `no relay, delivers at next message` | Cette TUI a été ouverte avec le vrai `vibe`. Fermez-la et ouvrez la conversation avec `vibe-diaulos --resume <identifiant de session>` (ou un simple `vibe` après `--shell`). Si `vibe-diaulos` dit qu'il n'y a pas de relais pour cette version de vibe, une mise à jour de vibe a changé ce qu'utilise le relais : les messages arrivent avec votre prochaine demande jusqu'à la mise à jour de Diaulos. |
| `'claude:<nom>' matches 0 live claude peers` | Cette session s'est terminée, a été renommée ou ne peut pas recevoir de messages (voir plus haut). Lancez `bridge.py list`. |
| `bridge.py remote …` affiche l'aide générale | La copie installée est plus ancienne : relancez l'installeur. |
| `needs a person at a terminal` | Lancez la commande vous-même dans un vrai terminal (pas par un agent, ni avec `!` dans Claude Code). |
| Un message distant revient avec `not delivered` | Sur l'autre machine, `remote status` indique qui peut écrire en premier, et `remote allow <machine> <motif>` élargit cette liste. Son `~/.agent-bridge/state/remote-gateway.log` donne la raison du refus. |
| L'outil `send` de Claude refuse les adresses `remote:` | La session a démarré avant la mise à jour : relancez `claude`. |
| Les messages distants n'arrivent plus | `bridge.py remote status` : lancez la passerelle si elle est arrêtée, et lisez `~/.agent-bridge/state/remote-gateway.log`. |

## État et limites

- **Expérimental.** Diaulos s'appuie sur des méthodes non documentées du language server d'agy (`SendUserCascadeMessage`, `StartCascade`…), sur les fichiers qu'écrit agy, sur le format de la boîte de réception de Claude Code, sur ses channels, en préversion de recherche, et sur la base où Codex liste ses conversations. Chacun peut changer sans préavis.
- Une session agy CLI n'est pas joignable avant son premier message, et le relais coûte à agy un appel d'outil lors de ce premier tour (`ensure-relay`, après le rappel du hook).
- `agy:new`, le relais automatique et les conversations Desktop lues sur disque demandent Antigravity Desktop sous Linux.
- Avec le canal, Claude Code affiche un écran de confirmation à chaque lancement. Mettez `AGENT_BRIDGE_CHANNEL=0` pour lancer sans lui : la boîte de réception n'en a pas besoin.
- Sous Windows, les règles d'autorisation de Claude Code ne couvrent pas les commandes PowerShell lancées par Claude : il peut demander confirmation avant d'exécuter les commandes du pont.
- **Mistral Vibe.** Le relais qui réveille une TUI ouverte s'appuie sur le protocole du serveur d'application de vibe et sur son lanceur, que vibe ne documente pas ; une autre version peut les changer (`vibe-diaulos` ouvre alors vibe sans le relais et le dit, ou `list` montre `relay stopped waking`). Un message envoyé pendant un tour rejoint ce tour. `/clear` donne une nouvelle adresse à la conversation ; l'ancienne devient une conversation fermée. `/branch` fait une copie avec sa propre adresse, servie en arrière-plan ; la TUI garde son adresse. `vibe:new` ne peut pas ouvrir de fenêtre TUI : ouvrez la conversation avec `vibe-diaulos --resume <identifiant de session>`. Une conversation qui se termine avant son premier message enregistré n'est plus listée. Pendant environ une seconde, quand `vibe-diaulos --resume` ouvre une conversation, `list` montre en plus un `vibe:<id>` vide avec `TUI: wakes on message`, et la conversation reprise comme fermée ; un message envoyé à ce moment arrive quand même à la conversation reprise, une seule fois. Si vous ouvrez une conversation pendant qu'un tour en arrière-plan y tourne, vibe refuse d'un côté avec « Session is already open », et le message attend. Le relais garde une garde : si le processus de la TUI de vibe se retrouve arrêté après la fin de son terminal, le relais le termine. Nos essais pilotés par script ont vu ce cas ; avec de vraies fenêtres GNOME Terminal, 0 fois sur 140, avec ou sans Diaulos. La cause n'est pas expliquée.

**Versions testées**

- Linux, Claude Code 2.1.301, agy 1.4.9 (language server 1.4.0, Gemini 3.8 Flash) : échange de messages et réveil de sessions inactives avec la CLI agy, Antigravity Desktop et Antigravity IDE ; sur Desktop, le relais partagé, le relais automatique, une conversation pas chargée depuis le lancement et `agy:new` ; avec la CLI agy, un terminal fermé et `agy:new-cli`. Pas encore vérifiés : les nouveautés Desktop sur l'IDE, et le hook `Stop` en écoute sous Desktop et IDE.
- Windows 11, Claude Code 2.1.296, agy (language server 1.4.0), Python 3.14 : hooks, réveil d'un agy inactif par le relais, réveil d'une session Claude interactive par le canal MCP, et messages dans les deux sens.
- Windows 11, Claude Code 2.1.355 (22/12/2026) : deux sessions lancées avec un simple `claude`, qui se réveillent par leur boîte de réception. Pas encore essayé : la boîte de réception d'un vrai Claude Code sous Linux (la suite de tests la couvre avec une fausse), et dans une session qui ignore les permissions.
- OpenAI Codex (22 décembre 2026) : Windows 11, CLI Codex 0.179.0 : un échange avec une session Claude Code, dans les deux sens, fenêtre Codex ouverte puis fermée ; un message pendant un tour ; une fenêtre ouverte avec `--no-daemon`. Pas encore essayés : un vrai Codex sous Linux ou macOS (la suite de tests couvre Linux avec un faux), et l'application de bureau de Codex.
- Mistral Vibe (13 novembre 2026) : Linux, vibe 3.1.2 avec `devstral-small` : le plugin et ses outils ; `vibe-diaulos` et l'aiguillage des usages hors TUI ; le réveil d'une TUI inactive, avant et après la première demande ; un message pendant un tour en cours ; l'expéditeur et le texte affichés à l'écran ; la frappe, Échap et les envois simultanés pendant un tour livré ; Ctrl+C, la fermeture du terminal et un relais tué ; `/clear`, `/branch` et `--resume` ; le journal du relais. `vibe-run` et `vibe:new` n'ont tourné que contre un faux `vibe`. Pas encore essayé : Windows (rien de la partie vibe n'y a tourné).
- Autres machines (6 novembre 2026) : une machine Linux et un second ordinateur sur un autre réseau, appairés par ntfy.sh, avec une session Claude Code de chaque côté : un refus et son avis, puis un message et sa réponse. Pas encore vérifié : la passerelle sur une vraie machine Windows (la suite de tests passe sous Windows en CI).

## Fonctionnement

Ces outils ne partagent aucun protocole : Diaulos s'appuie donc sur une boîte aux lettres en fichiers dans `~/.agent-bridge/`, et sur les points d'extension que chaque outil fournit. Pendant qu'agy travaille, un hook injecte le message avant son prochain appel au modèle ; quand il est inactif, l'un de ces chemins le réveille :

<p align="center"><img src="docs/images/architecture.svg" alt="Les expéditeurs écrivent dans la boîte aux lettres ~/.agent-bridge ; Claude est réveillé par sa boîte de réception ou son canal MCP, agy par son language server ou par agy -p, et les messages distants passent par la passerelle" width="900"></p>

Un lecteur réserve un message de manière atomique en le déplaçant dans `archive/` : deux lecteurs n'obtiennent donc jamais le même. Si la livraison échoue, le message retourne dans la boîte et sera retenté ; un lecteur tué en pleine livraison peut le perdre. Une TUI vibe ouverte reçoit le message par le relais de Diaulos placé entre la TUI et le serveur d'application de vibe, comme le « message d'une autre session » propre à vibe ; une vibe fermée par le mode print, `vibe --prompt-file … --resume`. Tous les détails, y compris la liste complète de ce que l'installeur modifie, sont dans les [coulisses](docs/INTERNALS.md) (en anglais).

**Ce qui est installé :** `~/.agent-bridge/` (le pont et ses données), le plugin `diaulos` dans `~/.vibe/plugins/`, un bloc balisé dans `~/.vibe/config.toml` et `~/.agent-bridge/vibe-diaulos` quand vibe 3 est installée, un bloc balisé dans `~/.codex/config.toml` quand Codex l'est, des hooks agy globaux dans `~/.gemini/config/hooks.json`, le serveur MCP `agent-bridge` pour Claude Code (portée utilisateur), les skills `agy-bridge` et `diaulos-remote` dans `~/.claude/skills/`, des règles d'autorisation dans `~/.claude/settings.json` et, avec `--shell` / `-Shell`, le wrapper `claude` (`~/.bashrc`, profil PowerShell, `AutoRun` de cmd) et la fonction `vibe` (`~/.bashrc`, profil PowerShell). Chaque fichier de configuration est d'abord sauvegardé en `<fichier>.bak-agent-bridge`, et le désinstalleur annule ces changements (les boîtes aux lettres et les clés restent, sauf avec `--purge`).

## Développement

Les tests n'utilisent que la bibliothèque standard (plus `cryptography` pour les tests entre machines, sautés sans elle). Ils tournent contre des doublures (un faux language server Antigravity, un faux `agy`, un relais local, et deux dossiers de pont qui jouent deux machines) dans des dossiers temporaires, et ne touchent donc jamais à vos vraies sessions :

```bash
python3 -m unittest discover -s tests -v
```

Les tests Desktop et agy CLI ne tournent que sous Linux. GitHub Actions lance la suite sous Linux (Python 3.8 et 3.12) et sous Windows, à chaque push et à chaque pull request. Le [journal de labo](docs/JOURNAL.md) consigne chaque expérience et chaque choix de conception.

## Licence

Apache License 2.0 — voir [LICENSE](LICENSE). Copyright 2026 Adrien.M (Dr1mS).
