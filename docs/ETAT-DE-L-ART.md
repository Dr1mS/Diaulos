# État de l'art : Diaulos face aux outils de coordination d'agents de code

*Première version : 6 novembre 2026. Mise à jour : 22 décembre 2026. Les étoiles et les dates de dernier commit ont été relevées ce jour-là avec l'API GitHub. Ces chiffres changent vite.*

## En bref

Il existe déjà plusieurs façons de faire travailler ensemble des agents de code (Claude Code, Gemini/agy, Codex, OpenCode…). Elles tombent dans cinq familles :

1. **Les boîtes aux lettres MCP.** Un serveur MCP stocke les messages et chaque agent vient les relever avec un outil. L'agent doit être en train de travailler pour lire son courrier : un agent inactif ne voit rien.
2. **Les orchestrateurs tmux.** Un script tape le message dans le terminal de l'agent (`tmux send-keys`) et lit l'écran (`capture-pane`). Ça réveille l'agent, mais en simulant un clavier : c'est fragile, et réservé à Linux et macOS.
3. **Les équipes intégrées d'un éditeur**, comme les *agent teams* de Claude Code. Elles fonctionnent bien, mais seulement entre agents de ce même éditeur.
4. **Les protocoles d'interopérabilité** (A2A, ANP). Ils visent des services en ligne et supposent des serveurs HTTP, des certificats, des annuaires. C'est disproportionné pour des sessions qui tournent dans un terminal.
5. **Les ponts entre sessions**, comme Diaulos. Ils relient des sessions déjà ouvertes, d'éditeurs différents, et réveillent celle qui reçoit.

**La place de Diaulos n'est pas vide.** La première version de ce document disait le contraire : elle avait manqué la cinquième famille, dont plusieurs projets existaient déjà. Le plus suivi, agmsg, a plus de 1 600 étoiles. open-agent-bridge réveille agy par la même méthode que Diaulos.

Ce que nous n'avons trouvé dans aucune des pages lues :
- le réveil d'une conversation agy existante dont le terminal est fermé ;
- les conversations Mistral Vibe.

Codex, que presque tous les autres ponts relient, manquait à Diaulos lors de cette recherche. Il a été ajouté le jour même (22 décembre 2026), y compris pour une conversation dont la fenêtre est fermée.

## Méthode

- Une session agy (Gemini) a fait une première recherche sur le web, puis vérifié chaque projet cité.
- Les dépôts, les étoiles et les dates ont été recoupés avec l'API GitHub.
- Le 22 décembre 2026, une session Claude Code a refait la recherche (web, GitHub, notes de version de Claude Code, Codex et agy) et ajouté la famille des ponts.
- Les descriptions viennent de la page de chaque projet. Nous n'avons pas installé ni testé ces outils, sauf mention contraire. « Non précisé » veut dire que la page ne le dit pas.
- Ce que nous disons des *agent teams* de Claude Code repose sur l'usage de l'auteur de Diaulos et sur de premiers essais limités (voir plus bas).

## Les outils proches

| Projet | Famille | Ce qu'il fait | Réveille une session inactive ? | Plusieurs éditeurs ? | Plusieurs machines ? | Étoiles, dernier commit |
|---|---|---|---|---|---|---|
| [mcp_agent_mail_rust](https://github.com/Dicklesworthstone/mcp_agent_mail_rust) (suite de [mcp_agent_mail](https://github.com/Dicklesworthstone/mcp_agent_mail), 2 257 ★) | Boîte aux lettres MCP | Identités, boîtes, fils de discussion, verrous consultatifs sur les fichiers, archive Git, index SQLite, interface en terminal et web | Non : les agents relèvent leur courrier | Oui (tout client MCP) | Possible via un transport HTTP MCP, sans chiffrement de bout en bout ni appairage | 339 ★, 2026-12-22 |
| [postal-mcp](https://github.com/tkellogg/postal-mcp) | Boîte aux lettres MCP | File de messages SQLite derrière un serveur MCP HTTP (`send_to_agent`, `check_mail`) | Non | Oui | Non | 4 ★, 2025-06-29 |
| [agent-deck](https://github.com/asheshgoplani/agent-deck) | Gestionnaire de sessions | Une interface en terminal pour piloter Claude, Gemini, OpenCode, Codex : worktrees, bacs à sable Docker, mode « chef d'orchestre » | Il relance des prompts à travers les processus qu'il gère, pas par un canal natif | Oui | Via SSH | 1 431 ★, 2026-12-22 |
| [swarmux](https://github.com/6missedcalls/swarmux) | Orchestrateur tmux | Lancer, écrire à, surveiller des agents Claude Code depuis un shell, avec `tmux` et `jq` | Oui, en simulant des frappes (`send-keys`) | Claude Code seulement | Non | 0 ★, 2026-02-27 |
| [Tmux-Orchestrator](https://github.com/absmartly/Tmux-Orchestrator) | Orchestrateur tmux | Hiérarchie orchestrateur, chefs de projet, ingénieurs, tous Claude, dans tmux | Oui, par tmux | Claude seulement | Non | 6 ★, 2025-08-01 |
| [AgentMux](https://github.com/markuswondrak/AgentMux) | Orchestrateur tmux | Pipeline déterministe (PM, architecte, codeur, relecteur) qui avance sur l'état de fichiers partagés | Par tmux | Oui (Claude, Gemini, Codex) | Non | 39 ★, 2026-05-17 |
| [orchestrator](https://github.com/MatchaOnMuffins/orchestrator) | Application de bureau | Plusieurs Claude Code en parallèle, chacun dans son worktree Git et sa branche | Sans objet : c'est l'humain qui pilote | Claude seulement | Non | 30 ★, 2026-06-30 |
| [claude-code-orchestrator](https://github.com/mohsen1/claude-code-orchestrator) | Orchestration par SDK | Équipes hiérarchiques de Claude Code lancées avec le Claude Agent SDK | Sans objet : le programme lance les agents | Claude seulement | Non | 20 ★, 2026-01-24 |
| Agent teams de Claude Code (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`) | Intégré à l'éditeur | Un chef d'équipe et des coéquipiers Claude, une liste de tâches partagée, des messages entre eux | Oui, en interne | Claude seulement | Non | Fonction expérimentale de Claude Code |
| [agmsg](https://github.com/fujibee/agmsg) | Pont | Messages dans une base SQLite partagée, avec des scripts `bash` ; sous Windows, par Git Bash | Oui pour Claude Code et Codex, par un service facultatif ; entre deux tours pour les autres ; agy : non précisé | Oui (Claude, Codex, Gemini, Copilot, agy, OpenCode…) | Oui, par un serveur à héberger, chiffrement de bout en bout en option | 1 633 ★, 2026-12-22 |
| [agent-bridge](https://github.com/raysonmeng/agent-bridge) | Pont | Une session Claude Code et une session Codex côte à côte ; surveille aussi les quotas | Oui : canal MCP pour Claude, app-server pour Codex | Claude et Codex seulement | Non précisé | 450 ★, 2026-12-22 |
| [open-cross-session](https://github.com/leeguooooo/open-cross-session) | Pont | Messages, fils et salons dans des fichiers JSONL ; macOS, Linux et Windows | Oui ; pour agy, il ouvre une conversation dédiée (`agy -p`), pas celle de l'utilisateur | Oui (Claude, Codex, agy, Cursor, OpenCode…) | Oui, en réseau local ou VPN, appairage avec un code à 6 chiffres, chiffré | 47 ★, 2026-12-22 |
| [open-agent-bridge](https://github.com/kevinArgueta96/open-agent-bridge) | Pont | Registre local et outils MCP, espaces de noms privés | **Oui, agy compris**, par son language server, comme Diaulos ; Claude par sa boîte de réception | Oui (Claude, Codex, OpenCode, pi, agy) | Oui, par un registre partagé, prévu pour un réseau de confiance | 20 ★, 2026-12-16 |
| [xsm](https://github.com/ysys143/xsm) | Pont | Messages, équipes et tableau partagé ; macOS et Linux seulement | Oui pour Claude et Codex ; agy et Devin : non, le message attend le prochain tour | Oui (Claude, Codex, agy, OpenCode, Devin…) | Oui, réseau pair à pair en option | 14 ★, 2026-12-11 |
| [claude-relay](https://github.com/vildanbina/claude-relay) | Pont | Questions et réponses entre sessions Claude Code | Oui, par un canal MCP, avec la même option de développement que Diaulos | Claude seulement | Non (sessions de la même machine) | 61 ★, 2026-09-03 |
| **Diaulos** | Pont | Messages entre sessions Claude Code, Codex, agy (CLI, Desktop) et Mistral Vibe, et entre machines | **Oui, par les points d'extension natifs** : boîte de réception ou canal MCP pour Claude, `codex queue` pour Codex, language server et `agy -p` pour agy, y compris une conversation au terminal fermé | **Oui (Claude, Codex, Gemini, Mistral)** | **Oui, par relais chiffré de bout en bout** | — |

## Ce que les éditeurs ajoutent eux-mêmes

- **Claude Code** a une messagerie entre sessions (`SendMessage`) depuis la version 2.1.224, et 2.1.234 sous Windows. Elle réveille une session inactive, mais ne relie que des sessions Claude.
- **Codex** a `codex queue` depuis la version 0.149.0 (20 août 2026) : la commande envoie un message à une session existante et la réveille. C'est par elle que passe Diaulos.
- **agy** a `/swarm`, en préversion depuis la version 1.5.5 : un coordinateur et des agents qui échangent sur un tableau partagé, tous dans agy.

Chaque éditeur règle donc le problème pour ses propres sessions. L'intérêt d'un pont est entre éditeurs différents.

### La boîte de réception de Claude Code : essai du 22 décembre 2026

Chaque session Claude Code ouvre une [boîte de réception](https://code.claude.com/docs/en/cross-session-messaging#the-sessions-inbox-socket) locale : un socket sous macOS et Linux, un canal nommé (*named pipe*) sous Windows. Nous l'avons essayée sous Windows avec Claude Code 2.1.355 et Haiku 5.5, sur une session lancée normalement, sans `--dangerously-load-development-channels` :

- **Session inactive :** le message la réveille, et la réponse arrive en une seconde environ.
- **Session occupée :** le message est lu pendant le tour en cours.
- **Consigne de prudence :** Claude Code ajoute lui-même qu'un message d'une autre session ne vaut jamais un accord de l'utilisateur.
- **Sans la clé de la session,** le message est perdu, alors que l'écriture semble réussir. Un pont doit donc vérifier la clé avant d'annoncer un envoi.
- **L'adresse de l'expéditeur n'est pas montrée à Claude** quand elle a la forme `claude:<nom>`. Le pont doit l'écrire dans le message.

Diaulos utilise maintenant ce chemin en premier, et garde le canal en secours. Claude Code donne l'adresse et la clé de la boîte au serveur MCP de la session, et le pont vérifie chaque arrivée dans la transcription. Deux réserves :
- Le format des messages n'est pas documenté : il peut changer sans prévenir.
- D'après la documentation, une session qui ignore les permissions garde le message jusqu'à l'accord de l'utilisateur. Nous ne l'avons pas essayé.

## Les protocoles

| Protocole | Rôle | Pourquoi ce n'est pas la même chose que Diaulos |
|---|---|---|
| [A2A](https://github.com/a2aproject/A2A) (Agent2Agent, Linux Foundation, 27 045 ★) | Interopérabilité entre applications d'agents : `AgentCard`, cycle de vie des tâches, gRPC, HTTP, JSON-RPC | Pensé pour des services exposés sur le réseau, avec authentification d'entreprise. Il faudrait un serveur HTTP par session de terminal. Diaulos pourrait un jour exposer ses sessions en A2A, mais A2A ne réveille pas un Claude Code inactif à lui seul. |
| MCP | Outils et contexte pour un agent | Le client appelle le serveur, pas l'inverse : un serveur MCP ordinaire ne peut pas déclencher un tour. Les *channels* de Claude Code (aperçu de recherche) ajoutent cette poussée ; c'est ce qu'utilise Diaulos. |
| [ACP](https://github.com/agentclientprotocol/agent-client-protocol) (Agent Client Protocol, 4 929 ★) | Relier un éditeur à un agent de code | Relation éditeur vers agent, pas agent vers agent. |
| [ANP](https://github.com/agent-network-protocol/AgentNetworkProtocol) (Agent Network Protocol, 1 504 ★) | Découverte et communication décentralisées entre agents (identités décentralisées) | Une vision à l'échelle d'Internet, loin du poste de développement. |

## Entre machines

Pour relier des agents sur des machines différentes, on rencontre trois approches :

- **Un VPN ou un réseau superposé** (Tailscale, WireGuard). Il donne une connectivité IP, mais demande une installation et des comptes, et il ouvre toute la machine plutôt que les seuls agents.
- **Un service en ligne.** Il demande un compte, et le fournisseur peut lire le code et les prompts qui passent.
- **Le modèle de [magic-wormhole](https://github.com/magic-wormhole/magic-wormhole)** (23 173 ★) : un code court, un échange de clés authentifié (SPAKE2) par un serveur de rendez-vous, puis un canal chiffré.

Diaulos suit l'esprit de magic-wormhole :
- **Appairage :** un code à usage unique contenant un secret de 256 bits, qui authentifie un échange X25519. Les deux personnes comparent ensuite un code à 6 chiffres.
- **Chiffrement :** une clé par paire de machines, une clé et un sujet de relais par sens, et des trames scellées en ChaCha20-Poly1305.
- **Transport :** les deux machines ne font que des requêtes HTTPS sortantes, vers ntfy.sh ou un relais auto-hébergé. Le relais ne voit que du chiffré.

Diaulos utilise un secret long plutôt qu'un PAKE. Le code est donc plus long à transmettre que celui de magic-wormhole, mais il n'y a pas de dépendance PAKE.

## Sécurité : l'authentification ne suffit pas

Les travaux sur la sécurité des systèmes multi-agents (OWASP pour les applications agentiques, les écrits de Simon Willison sur l'injection de prompt) répètent une idée. Prouver qu'un message vient bien d'un agent ne dit rien de ce qu'il contient. Un agent authentique a pu lire une page, une issue ou un fichier piégé, puis transmettre l'injection à ses pairs.

Diaulos traite les deux côtés :
- **Côté identité.** Sur une machine, l'expéditeur est déclaratif. Entre machines, le nom de la machine est prouvé par sa clé.
- **Côté contenu.** Un message d'un pair n'est jamais un accord de l'utilisateur, et un agent ne fait jamais pour un pair ce que ses propres permissions bloquent.
- **Les décisions qui ouvrent l'accès restent humaines.** Seule une personne au terminal peut appairer une machine ou élargir sa liste d'autorisations.
- **Les mots de la passerelle sont écrits localement.** Un refus renvoie un avis fixe, sans détail sur les sessions locales.

Diaulos ne protège pas une machine contre ses propres processus. Les expéditeurs locaux ne sont pas authentifiés, et la barrière du terminal se contourne par un programme qui tourne déjà sous le compte de l'utilisateur. Le README le dit explicitement.

## Agent teams de Claude Code et Diaulos : le coût des réveils

Les *agent teams* de Claude Code sont agréables à utiliser : un chef d'équipe répartit les tâches, les coéquipiers se parlent, et tout reste dans Claude Code.

En usage réel, l'auteur de Diaulos a constaté que les coéquipiers d'une *agent team* se réveillent entre eux **2 à 3 fois plus souvent que nécessaire**. Il a aussi eu l'impression que la consommation de tokens était environ deux fois celle de Diaulos. Les premiers essais ci-dessous ne confirment pas l'écart sur les tokens, et l'écart sur les réveils dépend du modèle.

Cette différence s'explique par la façon dont Diaulos réveille un agent. Chaque réveil fait relire à l'agent son contexte : c'est ce qui coûte des tokens.
- **Claude Code.** Une session dort jusqu'à l'arrivée d'un message sur son canal : pas d'interrogation périodique, pas de réveil programmé, pas de rechargement de cache.
- **agy.** Le relais ne lance un tour que lorsqu'un message attend. Les messages qui arrivent pendant ce temps sont livrés ensemble, en un seul tour.
- **Côté agent.** Un agent qui n'a rien à dire n'écrit pas, et rien ne le réveille par principe.

Pour transformer cette observation en chiffres, nous proposons un protocole de mesure reproductible :
1. **Tâche identique.** Une même tâche découpée en trois rôles (par exemple : planificateur, développeur, relecteur), sur le même dépôt et le même commit.
2. **Deux configurations.** Une *agent team* de Claude Code d'un côté, trois sessions Claude Code reliées par Diaulos de l'autre. Même modèle et mêmes consignes.
3. **Mesures.** Nombre de tours par agent, tours sans action utile (réveil suivi d'aucun outil ni message), tokens d'entrée et de sortie (`/cost` ou les journaux de session), durée totale, résultat (tests qui passent).
4. **Répétitions.** Au moins cinq essais par configuration, en notant la médiane et l'écart.

### Premiers essais, 22 décembre 2026

La tâche : écrire et relire un petit module Python (la prochaine date d'une expression cron), avec un planificateur, un développeur et un relecteur. Mêmes consignes, même modèle pour les trois agents, effort medium, Claude Code 2.1.355 sous Windows. Un test que les agents ne voyaient pas a réussi à chaque fois. `SendMessage`, la messagerie entre sessions intégrée à Claude Code, sert de troisième configuration.

Avec Sonnet 5.6 :

| | *Agent team*, essai 1 | *Agent team*, essai 2 | Diaulos | `SendMessage` |
|---|---|---|---|---|
| Réveils par un message | 11 | 7 | 4 | 4 |
| dont sans aucun outil | 6 | 3 | 0 | 0 |
| Tokens lus (milliers) | 1 216 | 1 039 | 813 | 789 |
| Tokens écrits (milliers) | 15,7 | 13,6 | 11,7 | 11,6 |
| Coût au tarif API | 0,62 $ | 0,44 $ | 0,48 $ | 0,49 $ |

Avec Haiku 5.5 :

| | *Agent team* | Diaulos | `SendMessage` |
|---|---|---|---|
| Réveils par un message | 18 | 16 | 8 |
| dont sans aucun outil | 5 | 5 | 0 |
| Tokens lus (milliers) | 2 549 | 2 611 | 1 781 |
| Tokens écrits (milliers) | 40,7 | 48,1 | 32,9 |
| Coût au tarif API | 0,07 $ | 0,07 $ | 0,06 $ |

- **Les réveils** : avec Sonnet, l'*agent team* en a eu 7 et 11, contre 4. Une partie vient des avis automatiques envoyés au chef quand un coéquipier s'arrête. Avec Haiku, l'écart disparaît presque : les agents reliés par Diaulos se sont envoyé 20 messages, souvent en copie ou pour remercier. Le nombre de réveils dépend donc surtout de ce que les agents décident d'écrire.
- **Les tokens** : Diaulos en a lu 22 à 33 % de moins avec Sonnet, et autant avec Haiku. Jamais la moitié. Le coût est du même ordre partout, car trois sessions séparées coûtent plus cher à démarrer.
- **Diaulos et `SendMessage`** font jeu égal avec Sonnet, et `SendMessage` fait mieux avec Haiku. Un seul essai ne dit pas si c'est le hasard.
- **Limites** : un ou deux essais par configuration au lieu de cinq, et une tâche courte où la relecture n'a trouvé aucun défaut important. Dans l'essai 1 de l'*agent team*, les permissions étaient données à la main. Avec des conversations plus longues, chaque réveil inutile coûte plus cher : cela reste à mesurer.

Les deux approches ne s'excluent pas. Les *agent teams* restent le plus simple pour une équipe 100 % Claude sur une machine. Diaulos devient utile dès qu'il faut mêler Claude et Gemini, réveiller des sessions qui existent déjà, garder la main sur qui réveille qui, ou passer d'une machine à l'autre.

## Ce qui distingue Diaulos

- **Les conversations fermées.** Une conversation Codex, agy ou Mistral Vibe dont le terminal est fermé est réveillée quand même. Nous n'avons pas trouvé cela ailleurs pour une conversation existante de l'utilisateur.
- **Mistral Vibe.** Aucun des autres ponts lus ne le mentionne.
- **Réveil natif.** La boîte de réception de Claude Code d'un côté, le language server d'agy et `agy -p` de l'autre : ni simulation de clavier, ni interrogation en boucle. open-agent-bridge le fait aussi pour agy.
- **Des sessions qui existent déjà.** Diaulos ne lance pas une équipe : il relie les sessions que l'utilisateur a déjà ouvertes. C'est le principe de toute la famille des ponts.
- **Sobriété.** La bibliothèque standard de Python suffit en local, sous Linux comme sous Windows sans WSL. Le paquet `cryptography` n'est demandé que pour le mode entre machines.
- **Messagerie entre machines appairée par un humain**, chiffrée de bout en bout, sans port ouvert ni VPN. open-cross-session et xsm ont aussi un mode entre machines.
- **Visibilité.** Avec [Paros](https://github.com/Dr1mS/Paros), chaque message vole d'un animal de bureau à l'autre.

Ses limites, en face :
- Il repose sur des méthodes non documentées du language server d'agy sur le format de la boîte de réception de Claude Code, et sur ses *channels*, encore en aperçu de recherche.
- Quatre familles d'agents (Claude Code, Codex, agy, Mistral Vibe) : plusieurs ponts en relient davantage, OpenCode ou Cursor par exemple.
- Un projet jeune et peu connu, face à des ponts plus suivis.
- Pas de verrous de fichiers ni de tableau de tâches partagé.
- Sa consommation de tokens n'a été mesurée que sur une tâche courte, un ou deux essais par configuration.

## Idées à reprendre

1. **Relier Codex** : fait le 22 décembre 2026, par `codex queue`.
2. **Verrous consultatifs sur les fichiers** (mcp_agent_mail). Quand Claude et agy travaillent dans le même dépôt, un agent réserve un fichier ou un motif avant de l'éditer, et les autres le voient.
3. **Un worktree par nouvelle session** (orchestrator, agent-deck). Une option `--worktree` pour `agy:new-cli` créerait un worktree Git et une branche, pour isoler chaque travailleur.
4. **Un tableau de tâches partagé** (agent teams) : tâches en attente, prises, terminées, pour éviter le travail en double.
5. **Une fiche de compétences par session** (`AgentCard` d'A2A). `list` montrerait ce que sait faire chaque session avant qu'on lui confie une tâche.
6. **Mesurer sur une tâche longue.** La tâche des premiers essais est trop courte pour conclure sur les tokens : il en faut cinq par configuration, avec des conversations qui grossissent.

## Sources

Ajoutés le 22 décembre 2026 :
- https://github.com/fujibee/agmsg
- https://github.com/raysonmeng/agent-bridge
- https://github.com/leeguooooo/open-cross-session
- https://github.com/kevinArgueta96/open-agent-bridge
- https://github.com/ysys143/xsm
- https://github.com/vildanbina/claude-relay
- https://github.com/PeterSR/claude-code-socket-transport (format des messages de la boîte de réception)
- https://code.claude.com/docs/en/cross-session-messaging
- https://github.com/openai/codex/releases/tag/rust-v0.149.0
- https://github.com/google-antigravity/antigravity-cli/blob/main/CHANGELOG.md

Dépôts consultés le 6 novembre 2026, chiffres relevés de nouveau le 22 décembre :
- https://github.com/Dicklesworthstone/mcp_agent_mail
- https://github.com/Dicklesworthstone/mcp_agent_mail_rust
- https://github.com/tkellogg/postal-mcp
- https://github.com/asheshgoplani/agent-deck
- https://github.com/6missedcalls/swarmux
- https://github.com/absmartly/Tmux-Orchestrator
- https://github.com/markuswondrak/AgentMux
- https://github.com/MatchaOnMuffins/orchestrator
- https://github.com/mohsen1/claude-code-orchestrator
- https://github.com/a2aproject/A2A
- https://github.com/agentclientprotocol/agent-client-protocol
- https://github.com/agent-network-protocol/AgentNetworkProtocol
- https://github.com/magic-wormhole/magic-wormhole
