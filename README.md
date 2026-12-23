# kq-social-templates

Gabarits visuels de kpopquiz.org / kpopVerse pour Instagram, Pinterest et Reddit. Aucun secret ici.

Usage: `python3 render.py spec.json out/` (Playwright + Chrome ou Chromium, Pillow).
Exemple complet: `example-spec.json` (news du 22/12/2026).

Formats produits:
- Instagram: slides 1080x1350, kinds `cover`, `list`, `question`, thèmes `pink` (#D13A6E) ou `violet` (#5B3CC4).
- Reddit: copie de la slide 1 (`"reddit": "cover"`).
- Pinterest: Pin 1000x1500 question à réponse cachée.

Règles: zéro photo d'idol, zéro logo ou pochette, aucun tiret cadratin ni demi-cadratin, aucun chiffre tapé à la main.
Polices: Unbounded et Inter, licence SIL OFL (fichiers dans assets/).

posts/: un dossier par jour (AAAA-MM-JJ_sujet): README.md (Instagram, Reddit, Pinterest: où poster, textes), article.md (article complet du jour pour le salon news, frontmatter prêt pour l'automatisation) et les images à côté.
Style news (22/12/2026): sobre, fond uni, étiquette K-POP NEWS, gros titre, résumé, source en bas, pas de mascotte sur les slides news.
Couleurs: alternance automatique (`"theme": "auto"`), voir previews/alternance/.
