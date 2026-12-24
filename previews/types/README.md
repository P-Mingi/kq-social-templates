# Types de contenu: un par jour, en rotation (proposition du 24/12/2026)

L'article news (`article.md`) reste quotidien. Instagram, Reddit et Pinterest changent de type chaque jour de la semaine. Chaque type a sa propre UI (v2 du 24/12), l'alternance rose/violet par slide et par jour reste automatique.

| Type | UI |
|---|---|
| Quiz (lundi) | Style news actuel (inchangé) |
| News (mardi) | Style news actuel (inchangé) |
| Did you know | Fond papier clair, énorme numéro en contour (01, 02, 03), source en étiquette colorée |
| Guess the group | Fond sombre "mystère", grand ? en filigrane, indices en tuiles numérotées, réponse avec tampon ANSWER |
| This or That | Écran coupé en deux couleurs, A en haut, B en bas, rond VS au milieu |
| Put it in order | Cartes blanches inclinées, puis frise verticale avec les dates |
| Week in K-pop | Fond papier avec bandeau titre "The week in K-pop", grands numéros 1 2 3, vote en boutons |

| Jour | Type | Instagram | Reddit r/kpop_Verse | Pinterest |
|---|---|---|---|---|
| Lundi | Quiz "Only true fans" | 10 slides: couverture, 4 questions, 4 réponses, fin | Post texte: 4 questions, réponses en balises spoiler, flair Quiz | Une des 4 questions, réponse cachée |
| Mardi | News du jour | 3 slides: news, faits clés, question aux fans | Post image (slide 1) + texte sourcé, flair News | Question evergreen sur le même groupe |
| Mercredi | Did you know | 4 slides: couverture, 3 faits sourcés | Post texte "3 facts", sources en lien, flair Quiz | Un des faits en question ("Which story inspired...?") |
| Jeudi | Guess the group | 3 slides: couverture, 3 indices, réponse | Post texte: indices, réponse en spoiler, flair Quiz | Les 3 indices, réponse cachée |
| Vendredi | This or That | 4 slides: couverture, 3 duels A ou B | Post sondage natif Reddit (2 options) ou texte "comment A or B", flair Quiz | Un duel "A or B?" |
| Samedi | Put it in order | 3 slides: couverture, 4 sorties mélangées, réponse avec dates | Post texte, ordre en spoiler, flair Quiz | La liste mélangée, réponse cachée |
| Dimanche | Week in K-pop | 3 slides: couverture, les 3 news de la semaine, vote | Post texte récap avec liens des sources, flair News | Question evergreen sur le groupe le plus cité |

Règles communes: chaque fait a sa source (admise), titres de chansons seulement (jamais de paroles), zéro photo, un groupe par post, rotation des groupes d'une semaine à l'autre, aucun sujet interdit.

## Aperçus

**Lundi, Quiz** (5 premières slides sur 10)
![quiz](1-lundi-quiz/apercu.jpg)

**Mardi, News** (post réel du 24/12)
![news](2-mardi-news/apercu.jpg)

**Mercredi, Did you know**
![dyk](3-mercredi-did-you-know/apercu.jpg)

**Jeudi, Guess the group**
![guess](4-jeudi-guess-the-group/apercu.jpg)

**Vendredi, This or That** (3 premières slides sur 4)
![tot](5-vendredi-this-or-that/apercu.jpg)

**Samedi, Put it in order**
![timeline](6-samedi-timeline/apercu.jpg)

**Dimanche, Week in K-pop**
![recap](7-dimanche-week-recap/apercu.jpg)

## Vidéo verticale (prototype du 24/12, à valider)

Une vidéo originale par jour, tirée du post du jour, 1080x1920, 13 à 16 secondes, sans son. Le même fichier part sur 4 plateformes. Rendu: `python3 video.py spec.json dossier` (liste des scènes dans le champ "video" du spec).

**Jeudi, Guess the group** (15 s: accroche, les 3 indices un par un, compte à rebours 3 2 1, réponse): [voir la vidéo](4-jeudi-guess-the-group/video_9x16.mp4)
![guess video](4-jeudi-guess-the-group/apercu-video.jpg)

**Vendredi, This or That** (14 s: accroche, 2 duels avec une barre qui se vide en 4 s, appel au commentaire): [voir la vidéo](5-vendredi-this-or-that/video_9x16.mp4)
![tot video](5-vendredi-this-or-that/apercu-video.jpg)

Zones sûres respectées: rien sous les 170 px du haut, les 440 px du bas, les 150 px de droite (boutons et légende des apps).

### Où poster la vidéo (même fichier, propre, sans filigrane)
| Plateforme | Où | Son | Texte |
|---|---|---|---|
| Instagram Reels | + > Reel, couverture = image 1 | son de la bibliothèque de l'app | légende Instagram du jour |
| TikTok | + > Importer | son de la bibliothèque de l'app | légende courte + 3 à 5 hashtags |
| TikTok (photo) | + > Importer > Photos: les slides Instagram du jour | son de l'app | même légende |
| Facebook Reels | Page > Reel | son de la bibliothèque de l'app | légende Instagram du jour |
| YouTube Shorts | + > Short > importer | son de la bibliothèque de l'app | titre = la question, description avec le lien quiz |

Règles: on poste toujours le fichier depuis GitHub, jamais une vidéo retéléchargée d'une autre app. Jamais de son extrait d'un clip. Le contenu des autres seulement via Duet, Stitch, Remix, ou avec leur accord et un vrai apport (réaction, voix off).

Après validation: vidéo pour les 7 types (quiz lundi, news mardi, did you know mercredi, put it in order samedi, recap dimanche à faire) et ajout à la tâche du matin.
