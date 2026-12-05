# KX — Kong X Capital — podcast

Pipeline de publication : chaque épisode est déposé à l'avance avec sa date. Une action GitHub
reconstruit chaque matin le flux RSS et la page du podcast, et un épisode n'y apparaît qu'à sa
date de publication. Spotify et Apple Podcasts lisent le flux et affichent les nouveaux épisodes
tout seuls.

- Flux RSS : https://yannick-donald.github.io/kx-podcast/feed.xml
- Page : https://yannick-donald.github.io/kx-podcast/

## Mise en route (une seule fois)

1. Créer le dépôt public `kx-podcast` sur GitHub, vide.
2. Pousser ce dossier sur la branche `main`.
3. Dans le dépôt : Settings → Pages → Source : **GitHub Actions**.
4. Lancer une fois l'action « Publier le podcast » (onglet Actions → Run workflow).
5. À partir du 4 janvier 2027, quand le flux contient au moins un épisode :
   - Spotify : Spotify for Creators → « J'ai déjà un podcast » → coller l'URL du flux.
     Un code de vérification est envoyé à l'e-mail du flux.
   - Apple : Apple Podcasts Connect → nouveau podcast → « Ajouter un flux RSS ».
   - YouTube (option) : YouTube Studio → Contenu → Podcasts → importer un flux RSS.

## Ajouter un épisode

1. Copier le MP3 dans `episodes/epNN.mp3`.
2. Ajouter l'épisode dans `podcast.json` avec sa date `publish_at` et sa durée en secondes.
3. Pousser. L'épisode sortira automatiquement à sa date.

Tester une date future : `python build_feed.py --out _site --now 2027-01-11T08:00:00+01:00`

## Tester avant la sortie

Le flux de test https://yannick-donald.github.io/kx-podcast/feed-preview.xml contient tous les
épisodes, même programmés. Il est marqué `itunes:block` : Apple ne le référence pas.
Ne jamais le soumettre à Spotify ou Apple : seul `feed.xml` est le flux officiel.

## Points d'attention

- Le dépôt est public : un MP3 programmé reste téléchargeable depuis GitHub par quelqu'un qui
  connaît son adresse, même s'il n'est pas encore dans le flux.
- Ne jamais changer le `guid` d'un épisode publié : les plateformes le traiteraient comme un
  nouvel épisode.
- Contenu pédagogique, pas un conseil financier. Aucune donnée client dans ce dépôt.
