# Journal des modifications – Passermark

**English :** [CHANGELOG.md](CHANGELOG.md) · [Deutsch](CHANGELOG.de.md) · [Magyar](CHANGELOG.hu.md) · **Français** · [Español](CHANGELOG.es.md)

> Ce journal contient les versions depuis **1.10.0** en français. L'historique complet :
> [CHANGELOG.md](CHANGELOG.md) (anglais) ou [CHANGELOG.de.md](CHANGELOG.de.md) (allemand).

## 1.21.7

- Réinitialisation dans le dialogue d'impression : un champ jaune au symbole de réinitialisation se trouve directement sous l'onglet pas et répétition. Il remet tout à zéro, y compris le pas et répétition avec pas 2 ; seule l'imprimante reste. La méthode d'impression Windows reste aussi - elle est enregistrée par imprimante et n'appartient pas au travail en cours.
- Fenêtre plan et affiche : l'ancien bouton « Standard » est désormais jaune et s'appelle « Réinitialiser au standard » ; il écarte aussi les écarts des plans isolés ; imprimante, fichiers et quantités restent.
- Indication PostScript sous Windows : quand « PostScript » est choisi, le dialogue d'impression interroge le pilote une fois en arrière-plan. Si le pilote ne sait pas le PostScript, sous « Méthode d'impression » figure un avis disant que l'envoi se fait en raster ; l'avertissement pour les gros travaux n'offre plus « envoyer en PostScript » sur une telle imprimante.
- Plus de points de mesure dans druck-vorschau.log : l'envoi est relevé par parties - préparer, imposer, enregistrer, couleur, pilote ; la vue des planches mesure le temps total du clic à la fenêtre et le temps de construction de la fenêtre avec les images d'aperçu ; mesuré aussi : les formats de page, le pas et répétition, et le changement d'imprimante.
- Corrigé : « Calibrer ... » dans la fenêtre plan et affiche restait toujours en gris - le bouton cherchait une fenêtre de document comme parent, que la fenêtre de plan n'a pas. Il prend désormais une fenêtre de document ouverte ; sans matériau connu, il ouvre la fenêtre de calibrage avec l'imprimante seule.
- Le dialogue d'impression montre à chaque impression si le calibrage de la condition d'impression est appliqué - « Appliqué à cette impression ... » ou « NON appliqué » avec la raison. Le journal de l'extension note core-calibration avec la condition et son effet.
- Avec le choix de rouleau « Automatique », la boîte de calibrage montre désormais quelque chose aussi : si tous les rouleaux portent le même matériau, son calibrage y figure ; sinon un avis. Un rouleau sans matériau ne reçoit pas de calibrage, et la boîte le dit.
- Annuler l'envoi sous Windows : pendant que Passermark envoie via le pilote Windows, une fenêtre de progression avec Annuler reste ouverte, aussi dans l'impression de plan et d'affiche. À l'annulation, rien n'arrive plus dans la file d'attente Windows, et le journal porte cancelled à true.

## 1.21.6

- Baches de test : ArgyllCMS génère désormais les bandes de test, adaptées à l'instrument de mesure choisi, par exemple i1Pro, i1Pro3+ ou ColorMunki. Rapide environ 250 champs, complet environ 950, niveaux de gris 50 ou 100. Papier A4, A3, Letter ou un format de rouleau propre largeur par longueur ; contenu coin gris, les dégradés des trois canaux et rouge, vert et bleu, plus des couleurs mélangées réparties uniformément qu'ArgyllCMS ajoute. La fenêtre montre combien de bandes sortent par page.
- Mesure : « Mesurer les bandes ... » ouvre une fenêtre de terminal ; ArgyllCMS guide bande par bande et signale une rangée mal mesurée ; ensuite le résultat arrive de lui-même dans la fenêtre. Pour les instruments sans mode bande, il existe « champ par champ ». Une mesure interrompue peut être reprise.
- Le bache de test appartient à la condition d'impression : il est enregistré avec elle, ainsi tout le monde mesure le même bache ; « recréer » demande confirmation puis supprime référence et correction.
- Impression : le dialogue d'impression reste pour le bache de test en taille originale ; par l'impression de plan il existe une entrée propre. Corrigé : par l'impression de plan, le bache aurait reçu la correction ; c'est désormais empêché.
- Corrigé : l'aperçu recto verso du dialogue d'impression dessinait toujours le verso au format du recto ; les formats mêlés restaient écrasés. Le verso a désormais son propre format, recto et verso se tiennent côte à côte ou l'un sous l'autre à la même échelle, et la zone imprimable est dessinée pour chaque page séparément.
- Méthode d'impression par imprimante sous Windows : dans le dialogue d'impression, sous l'imprimante, la nouvelle ligne « Méthode d'impression » ; au choix : valeur des paramètres, raster automatique, raster avec JPEG, PostScript, vectoriel. Chaque imprimante retient sa méthode ; pour toutes les autres, la valeur de Fichier → Paramètres continue de s'appliquer. Une imprimante en impression directe montre la ligne en gris, car le PDF va alors à l'appareil sans pilote. Le choix vaut partout où Passermark imprime via le pilote Windows, aussi dans l'impression de plan et d'affiche.
- Avertissement pour les gros travaux : si plus d'environ 1,5 Go de données raster iraient au pilote, Passermark demande avant l'envoi ; on peut alors envoyer en PostScript (retenu pour cette imprimante), rastériser quand même ou annuler.
- Corrigé : la ligne « Ajustement » faisait clignoter le dialogue d'impression : fenêtre étroite, ses champs alternaient entre côte à côte et l'un sous l'autre, et le dialogue reconstruisait la disposition en boucle - à chaque bascule la fenêtre était redessinée et l'aperçu recalculé, jusqu'au « ne répond plus » sur les gros fichiers. La ligne garde désormais une largeur minimale fixe, le texte d'avis se coupe simplement en lignes, le chemin d'enregistrement apparaît en info-bulle ; valable aussi pour l'impression de plan et d'affiche. L'aperçu, en outre, ne se recalcule que lorsque quelque chose change réellement.
- Corrigé : la fenêtre de calibrage du dialogue d'impression restait accrochée à la fenêtre principale comme dialogue modal ; sous des gestionnaires de fenêtres type GNOME elle atterrissait donc dans le coin de l'écran de la fenêtre principale et entraînait la fenêtre principale au déplacement. Elle appartient désormais à la fenêtre depuis laquelle tu l'ouvres, apparaît centrée au-dessus sur le même écran, se déplace seule et se ferme avec cette fenêtre. Elle ne grandit jamais plus que l'écran ; si la place manque, le contenu défile. La ligne « Calibré le ... » du dialogue d'impression se met à jour dès que tu enregistres dans la fenêtre de calibrage ou que tu la fermes.
- Matériau de l'appareil dans la fenêtre de calibrage : dès qu'une imprimante est choisie, la fenêtre demande en arrière-plan ce qui est chargé ; le bouton « Lire de l'appareil » redemande. Les rouleaux des traceurs figurent dans la liste des matériaux avec leur support, via l'extension, sinon via IPP ou SNMP ; sur les traceurs, le premier rouleau est présélectionné. Les appareils avec RIP comme Fiery ou PRISMAsync annoncent via IPP ce qui se trouve dans les bacs - cela figure sous la liste, avec la raison quand l'appareil n'annonce rien. Les types de papier du pilote figurent aussi dans la liste, comme « Pilote - ... ». L'affectation reste ton choix : l'impression de plan lie le calibrage au matériau du rouleau, le dialogue d'impression normal au type de papier du pilote, et la désignation du bac ne colle pas toujours au nom du pilote.
- Dossier ArgyllCMS : sous « 3 - Mesurer » figure d'où vient ArgyllCMS, à côté le bouton « Dossier ArgyllCMS ... ». Si Passermark ne le trouve pas à la création ou à la mesure, le message propose directement « Choisir un dossier ... » ; on peut choisir le dossier lui-même ou le dossier bin à l'intérieur, et Passermark retient le choix. Valable aussi pour la mesure du papier.

## 1.21.5

- Conditions d'impression : imprimante + matériau + couleur ou niveaux de gris. Pour chaque condition, Passermark crée un fichier, sans droits d'administrateur. Recherche dans cet ordre : dans le dossier de l'administration, nouveau champ « Calibrages : », par exemple un partage réseau ; dans le dossier d'impression commun sous kalibrierung ; sinon chez l'utilisateur, avec la mention « enregistré seulement pour toi ».
- « Ajustement » dans le dialogue d'impression et dans la fenêtre plan et affiche : luminosité, contraste, température pour cette seule impression ; ensuite tout revient à 0.
- « Enregistrer pour ce matériau » transforme l'ajustement en correction fine de la condition d'impression ; elle vaut alors à chaque impression sur ce matériau, pour tous.
- Agit seulement là où Passermark rastérise elle-même : voies d'impression d'extensions et Windows en mode raster. Sur les autres voies, le champ est grisé, avec la raison dessous.
- Les extensions peuvent remettre leur calibrage : s'enregistrer avec calibrate à api.add_route et exiger la version 1.21.5 dans addon.json ; le noyau reprend les valeurs enregistrées à la première impression par matériau ; la courbe propre et la table de réglages de l'extension deviennent superflues.
- Les dossiers d'impression communs existants continuent de fonctionner ; relancer une fois la configuration du dossier commun pour que le dossier kalibrierung soit créé.

## 1.21.4

- Journal des modifications dans le PDF résultat : chaque retouche de Passermark est notée dans le PDF - règles de couleur, fond perdu, CMJN, réparations, maintien du RVB, rastérisation, CutContour, imposition et tous les autres outils, dans le programme, en ligne de commande et dans les flux. Une entrée dit ce qui a été fait, quand et avec quelle version ; des réglages, seuls ceux qui s'écartent du défaut figurent.
- Enregistré dans l'historique XMP standard : Acrobat et d'autres programmes l'affichent aussi, et les entrées d'InDesign et d'autres programmes sont conservées. Affiché dans Propriétés, dans le nouvel onglet « Modifications », et à inspect.
- Aucune entrée quand le fichier reste inchangé. Les PDF chiffrés et les PDF au XMP cassé sont laissés tranquilles ; un travail n'échoue jamais à cause du journal. Pas encore incluses : les retouches directement dans la fenêtre - texte et objets, tourner ou supprimer des pages ; elles ne passent pas par des travaux.
- La barre latérale peut se détacher en fenêtre propre : elle retient sa place après le redémarrage ; si l'écran est débranché, elle revient à côté de la fenêtre principale. Icônes propres au détachement et à l'arrimage, créées dans le style des existantes.

## 1.21.3

- Jeux pour les voies d'impression d'extensions : une voie peut s'enregistrer pour les jeux avec api.add_route ; Passermark l'appelle alors une fois par jeu, et job.parts porte chaque plan de l'impression avec son PDF, son rouleau, son orientation, sa quantité et son titre. job.copies donne le nombre de jeux, job.collate s'ils sont triés par jeu ; les copies sont faites par l'appareil, comme avec le pilote d'imprimante. Si un plan apparaît deux fois dans un jeu, sa page est deux fois dans ce PDF. Les voies sans cet enregistrement continuent feuille par feuille, rien ne change pour elles.
- Niveaux de gris pour les voies d'impression d'extensions : avec l'option gris activée, Passermark convertit au préalable chaque PDF en gris pur pour les impressions en niveaux de gris, comme par LPR depuis la 1.21.2, et marque le travail en conséquence ; si la conversion échoue, rien ne sort. Sans l'option, tout reste comme avant - les voies qui produisent leur gris elles-mêmes n'ont pas besoin de Ghostscript pour cela.
- Compatibilité : api.add_route ignore désormais les options inconnues ; les extensions ultérieures ne cassent ainsi plus les extensions existantes. Qui utilise les nouvelles options devrait exiger la version 1.21.3 dans son addon.json.

## 1.21.2

- Corrigé : l'impression en niveaux de gris par les voies d'impression directe LPR et port 9100 restait sans effet depuis la 1.20.3 - le travail sortait en couleurs. Ces voies ne peuvent pas demander des niveaux de gris à l'appareil, seul IPP le peut ; jusqu'à la 1.20.2, Passermark rastérisait donc avant en gris, et cette étape s'est perdue avec la refonte de plan et affiche. Désormais le PDF est converti en gris pur avant l'envoi ; les lignes et le texte restent des vecteurs, les plans restent nets.
- Si la conversion n'est pas disponible, par exemple sans Ghostscript, le travail s'interrompt avec un message ; il ne sort jamais en couleurs.
- L'impression en couleurs par ces voies est inchangée ; avec le pilote Windows, avec IPP et avec la voie d'impression d'une extension, le gris fonctionnait déjà.
- Dans le journal druck-direkt.log apparaît gray_pdf: true pour les travaux en gris, et le nombre d'octets diffère de l'impression couleur - c'est ainsi que l'on vérifie tout de suite à l'appareil si cela a pris effet.
- Formes «au format final» : le remplissage débordant dépasse désormais aussi la ligne de découpe à cet endroit - en vectoriel, prolongé en miroir ou étiré au-delà du format final, comme avec le fond perdu généré ; le nouveau réglage «Type de remplissage débordant» choisit. En miroir, il amène dans le remplissage le contenu du bord inversé ; étiré, il l'étire - avec du texte au bord, étiré est le bon choix.
- Le remplissage débordant dépasse toujours d'au moins la valeur réglée au-delà de la ligne de découpe et grandit avec la forme si elle dépasse le format final ; le fond perdu réel du fichier prime ; avec une couleur fixe de remplissage, on obtient un bord uniforme de cette couleur ; l'aperçu montre le remplissage débordant.
- Corrigé : avec les formes «au format final» le remplissage débordant manquait et le fond perdu existant était même rogné. Autour du motif et de la contour, le remplissage débordant continue de venir des pixels voisins - là, le motif repose le plus souvent sur fond blanc et le miroir n'en tirerait que du blanc vers l'extérieur ; le nouveau réglage n'est donc disponible que pour «au format final».

## 1.21.1

- Un seul chemin pour les rouleaux : relire les rouleaux dans la fenêtre plan et affiche, interroger les rouleaux et l'impression passent maintenant par la même fonction, qui interroge d'abord l'extension puis l'appareil, comme auparavant. La fenêtre de plan et l'impression montrent les mêmes rouleaux, avec tous les détails fournis par l'extension, par exemple le grammage ; après avoir relu les rouleaux, le rouleau indique « de l'appareil (extension) » et les papiers arrivent aussitôt dans le calibrage.
- Corrigé : en 1.21.0, les boutons pour relire les rouleaux et pour les interroger contournaient l'extension et lisaient les rouleaux sans elle ; l'impression interrogeait déjà l'extension.
- Corrigé : la fenêtre de réglages des extensions était trop étroite ; le contenu est maintenant entièrement visible.
- Nouveau test qui vérifie le chemin par les boutons.

## 1.21.0

- Extensions : des solutions pour un appareil précis, par exemple un chemin d'impression propre, des rouleaux venus directement de l'appareil ou un calibrage par papier ; elles ne font pas partie de l'installation et se posent seulement là où on en a besoin. Nouvel onglet « Extensions » à droite après « Poster », aussi via le menu plan et poster et le panneau d'outils.
- Installation en un clic : les extensions disponibles viennent du dépôt Passermark sur GitHub, chaque fichier est vérifié contre sa somme de contrôle, sans jeton ni compte. Les mises à jour sont cherchées en même temps que celle du programme, demandées une fois par nouvelle version et, sur demande, appliquées par extension automatiquement ; les réglages sont conservés.
- D'autres sources sous Extensions -> « Sources ... » : des dépôts GitHub d'autres fournisseurs, avec un avertissement que les extensions contiennent du code ; chaque extension ne se met à jour que depuis sa source d'origine. Installation depuis un fichier : tout ZIP avec un dossier d'extension et son addon.json, plusieurs extensions dans un ZIP aussi ; sans fichier de sommes de contrôle à côté, un avis s'affiche d'abord.
- La suppression est complète : fichiers, réglages, choix du chemin d'impression et journal ; les réglages peuvent être conservés sur demande. Par extension il y a marche/arrêt, réglages et son propre journal (addon-<id>.log) ; une extension défaillante est désactivée pour la session, Passermark continue de tourner.
- Plan et poster : avec une extension installée pour l'imprimante choisie, la fenêtre montre un badge à côté de l'imprimante ; là, vous choisissez le chemin d'impression (celui de l'extension ou « comme réglé ») et ouvrez ses réglages. Une extension peut fournir les rouleaux de l'appareil et poser des valeurs par défaut, par exemple l'orientation ; ce que vous avez enregistré comme réglage par défaut prime. Sans extension, tout se comporte comme en 1.20.3.
- Impression directe : si l'appareil refuse le rouleau, le type de papier ou le mode niveaux de gris, Passermark s'interrompt avec un message ; avant, le travail partait quand même et restait bloqué à l'appareil ou sortait en couleur.
- Outils : nouveau groupe « plan et poster » avec « rouleaux des imprimantes » et « extensions ».
- Administration : nouvelle clé de configuration addons ; enabled coupe les extensions complètement, online seulement la requête GitHub, user_sources décide si les utilisateurs peuvent ajouter leurs propres sources, sources prescrit des sources pour tous ; les extensions pour tous les utilisateurs vont dans le dossier d'administration sous addons/.
- Divers : l'outil RVB s'appelle partout « Tidy up RGB » en anglais.
- Pour les développeurs : docs/addons.md (structure, addon.json, interface API 1), docs/addon.schema.json (schéma JSON pour les éditeurs), tools/build_addon.py (emballe une extension en ZIP avec .sha256) et tools/run_tests.sh (passe aussi par les tests des extensions) ; le setup et l'AppImage embarquent désormais les modules standard que les extensions peuvent utiliser.
## 1.20.3

- Signaler une erreur : accessible par l'icône insecte à côté de « Aide » ; anonymement (journaux nettoyés, aperçu modifiable) vers issue.passwright.eu ou via le formulaire GitHub prérempli ; désactivable dans l'administration.
- RGB pour les RIP : nouveaux points de contrôle pour le RVB sans profil, le gris ou le noir en RVB et les profils suspects ; « soigner le RVB » fait partie de « tout réparer » et est maintenant aussi un outil qui crée un nouveau document.
- Outil « rastériser ... » : 150, 300 ou 600 dpi, niveaux de gris seuls et bords durs en option ; crée un nouveau document consultable avant impression, aussi en ligne de commande.
- Chemin d'impression direct vers l'appareil (IPP, LPR ou port 9100) seulement comme cas particulier derrière le bouton « chemin d'impression ... ».
- Contrôle plus rapide sur les plans CAO : le contrôle des calques ne lit plus que les commandes utiles.
- Corrigé sous Windows : l'enregistrement dans l'administration installée ne s'interrompt plus, et le réglage « journaux d'erreurs désactivés » vaut maintenant aussi pour druck-windows.log.
- Plan et poster : inchangés, comme en 1.20.2.
## 1.20.2

- Profils de contrôle : le contrôle suit un profil qui détermine, point par point, s'il est signalé en erreur, avertissement, remarque ou pas du tout, avec des seuils (résolution, plus petit corps, épaisseur de trait, fond perdu, couverture d'encre, version PDF/X ...). Intégrés : standard, offset (proche du PDF/X-4), offset feuille GWG (GWG2015), impression numérique, grand format et écran ; profils propres dans l'éditeur de profils, avec import et export en JSON, choisis dans le panneau de contrôle ou sous Document -> profil de contrôle. La ligne de commande et les flux contrôlent toujours avec « standard » sauf indication contraire, le résultat reste ainsi reproductible.
- Nouveaux points de contrôle : couverture d'encre au-dessus de la limite (les zones sont trouvées avec Ghostscript), version PDF/X trop ancienne, Courier comme police de substitution possible, seuils de résolution propres pour les graphiques au trait.
- Panneau de contrôle repensé pour la barre latérale étroite : les constats groupés par nature servent d'aperçu, seuls les groupes avec erreurs sont dépliés ; chaque constat montre pages, message et un lien de réparation ; la vue se choisit dans une liste déroulante ; un nouveau clic sur un constat saute à l'endroit suivant.
- Rapport de contrôle en PDF : le résumé en tête, puis les pages originales concernées avec des repères encadrés et numérotés ; aussi en ligne de commande avec inspect --report.
- Tout réparer : répare en une passe les calques, les pages HDR, les polices, les dégradés, les tons directs -> CMJN, le RVB -> CMJN, la surimpression et le fond perdu, puis déclare le fichier en PDF/X-4 ; chaque étape se désactive au préalable, et vous voyez ensuite ce qui reste à la main ; aussi disponible en tâche autofix pour les flux et la ligne de commande.
- Plan et poster : le document ouvert se transmet directement, modifié ou non, par le bouton « Plan et poster » ou le menu ; chaque fichier de la liste est contrôlé, une colonne « contrôle » montre le résultat par plan, et Passermark demande avant d'imprimer en cas d'erreur ; profil colorimétrique, intent et réglage couleur du pilote choisissables pour une seule impression, à titre d'essai, jamais enregistrés.
- Impression : nouveau réglage « désactiver le réglage couleur du pilote (cette impression seulement) », via ICM sous Windows et l'option pilote correspondante sous Linux ; une impression de plan ne modifie plus le profil colorimétrique des impressions normales suivantes.
- Corrigé : « texte plus petit que ... » indique maintenant la page du plus petit texte ; si une image trop grossière avait déjà été signalée sur une page, les autres images à peine trop grossières y sont maintenant signalées aussi.
## 1.20.1

- Détacher la barre latérale : le bouton à gauche de la page emmène pages, contrôle, couleur, aperçu de sortie et édition dans leur propre fenêtre ; la page elle-même s'élargit. Un second clic ou la fermeture de la fenêtre rembarre la barre, avec le même onglet devant.
- La fenêtre montre toujours le document au premier plan et suit les onglets de documents ; résultats de contrôle, réglages de couleur et vignettes sont conservés. Taille et position sont retenues jusqu'à la fin du programme, et les raccourcis clavier fonctionnent aussi quand la fenêtre de la barre a le focus.
## 1.20.0

- Surimpression contrôlée et corrigée : le contrôle signale les objets surimprimant en blanc comme erreur (ils disparaissent à l'impression) et les petits textes noirs défoncés jusqu'à 12 pt comme avertissement (risque de fausse couleur), avec leur emplacement ; « Corriger la surimpression » (Contrôle -> transparence) modifie exactement ces endroits sans Ghostscript ; l'épreuve sur écran et la pipette simulent la surimpression (activées par défaut).
- Aperçu de sortie (Couleur -> aperçu de sortie, Ctrl+Alt+Y) : séparations pour afficher et masquer chaque encre y compris tons directs ; couverture d'encre avec limite - les zones au-dessus sont cerclées de rouge, avec la valeur maximale et la part de la page au-dessus ; sous la souris, les valeurs par encre et leur somme.
- Règles de couleur (Couleur -> règles de couleur) : petits textes et lignes fines en noir RVB, gris ou quadrichromie passent à 100 % K ; les tons directs se renomment, se fusionnent (« HKS 43 K » / « HKS43K ») ou se convertissent en CMJN ; les contours de découpe s'unifient sous un nom (défaut CutContour), avec surimpression au choix.
- Créer le fond perdu (Pages -> créer le fond perdu) : les marges sont inversées ou étirées (défaut 3 mm), tout reste vectoriel ; le format final et le fond perdu sont ensuite correctement définis, le fond perdu existant reste intact, seul le manquant est complété.
- Marge de sécurité dans le contrôle : textes et logos à moins de 3 mm du format final donnent un avertissement avec emplacements ; la mention « fond perdu insuffisant » renvoie maintenant à « créer le fond perdu ».
- Fond perdu dans le dialogue d'impression : en présence d'un fond perdu, une indication montre pages et taille et « utiliser le fond perdu existant » est présélectionné ; le fond manquant n'est ajouté qu'à la demande (« compléter le fond manquant à l'impression », désactivé par défaut, inversion ou étirement) ; les repères de coupe sont toujours au format final.
- Ligne de commande : nouvelles tâches règles de couleur et création de fond perdu, surimpression comme correction préflight, ainsi que les réglages d'impression doc_bleed, bleed_fill et bleed_mode.
- Corrigé : les fenêtres écrasées prennent la hauteur de leur contenu ; plus de plantage à l'impression (« _FitHeight ») ; les libellés de champs ne disparaissent plus dans les fenêtres étroites ; un fond perdu de 0 mm se comporte à l'identique avec ou sans repères de coupe ; l'épreuve sur écran et l'aperçu CMJN fonctionnent aussi avec Pillow 10.2 (Ubuntu 24.04) ; Ctrl+Alt+Y ramène l'aperçu de sortie au premier plan ; deux actions ne portent plus le même nom interne.
## 1.19.9

- Définir les cadres de page (menu Pages) : zone d'affichage, fond perdu, format final et cadre d'objet en écart du bord de feuille en mm, pour toutes les pages ou les pages choisies ; « Fond perdu = format final + 3 mm » en un clic.
- Rechercher et remplacer (Ctrl+H) : remplace dans la police d'origine, avec un avis quand des caractères manquent dans le sous-ensemble incorporé.
- Comparer avant/après : le fichier enregistré à côté de l'état actuel, les changements marqués en rouge, avec un pourcentage.
- Les images CMYK avec profil incorporé s'ouvrent en PDF avec ce profil comme output intent.
- Fenêtres étroites : les panneaux latéraux et les fenêtres de réglage à droite (dialogue d'impression, données variables, séparer les objets, CutContour …) rétrécissent au lieu de couper, les étiquettes passent au-dessus des champs, les textes se replient, les boutons s'alignent en colonnes égales ; la barre d'outils se réduit à ses symboles.
- Corrigé : la mesure avec Ctrl s'aligne de nouveau sur les bords d'image et de vecteur, et le réticule apparaît sur la page sous la souris ; l'épreuve sur écran fonctionne sans modifier d'abord le dialogue (surtout sous Windows) ; plus de plantage à la fermeture pendant un contrôle couleur ou une réparation ; seul l'ouverture d'un autre fichier compte pour le dernier dossier utilisé.
## 1.19.8

- Fichier → Exporter en image (Ctrl+Alt+E) : les pages en PNG, JPG ou TIFF, un fichier par page ou un TIFF multipage ; RGB, niveaux de gris ou CMYK avec profil d'impression, fond transparent en PNG. Aussi en ligne de commande (passermark-cli export) et comme étape de flux.
- Le SVG s'ouvre en PDF vectoriel via rsvg-convert (désormais inclus dans l'AppImage) ; la barre d'état indique avec quoi il s'est ouvert, et un avis apparaît quand des parties ont été tramées.
- Couleur : le CMYK existant est lu avec le profil de séparation du fichier (output intent) au lieu du SWOP par défaut de Ghostscript ; l'aperçu des couleurs montre avant et après avec le même profil et indique quel cas s'applique ; sous Fichier → Propriétés figurent le profil de sortie, les espaces colorimétriques et les profils intégrés.
- Les boîtes de dialogue de fichiers s'ouvrent dans le dernier dossier utilisé (y compris après un redémarrage), l'arrangement des pages survit à un redémarrage, et la barre d'état affiche la version en cours (« Actuel : v1.19.8 »).
## 1.19.7

- Passermark peut désormais se mettre à jour tout seul : un tag v… démarre automatiquement les builds Linux et Windows, et les deux attachent leurs fichiers avec leur somme de contrôle à la parution. Un tag avec suffixe comme v1.19.8-test1 devient automatiquement une préversion.
- Le texte de parution vient de la section ## 1.19.x correspondante des journaux (anglais et allemand) ; la boîte de dialogue de mise à jour affiche exactement ce texte. Rédigez la section avant le tag.
- Si une installation ne peut pas se mettre à jour, la boîte de dialogue indique pourquoi : les fichiers sont encore en cours de build, ou Passermark s'exécute depuis un dossier source.

## 1.19.6

- Passermark peut désormais être traduit avec un tableau, sans toucher au code. Dans Fichier → Paramètres → Langue, « Exporter le modèle de traduction … » écrit le tableau avec tous les textes (CSV ou JSON) ; si une langue est sélectionnée, sa traduction précédente y figure déjà. « Importer une traduction … » vérifie le fichier et l'installe pour l'utilisateur ; les placeholders défectueux comme {0} sont refusés avec les textes concernés.
- Les traductions importées sont stockées en JSON et n'exécutent jamais de code.
- Nouvelles commandes CLI : passermark-cli lang list, export, import, check, install, remove.

## 1.19.5

- La vue revient à la même page et au même endroit après réorganisation des pages, ainsi qu'après passage d'une à plusieurs pages et retour.
- La barre de défilement de l'aperçu du document affiche à nouveau l'indicateur, comme les barres des panneaux latéraux (Outils, Précontrôle …).
- Barre d'outils droite : en rétrécissant, le texte passe d'abord sur deux lignes, puis seulement les titres disparaissent ; le « ? » garde titre et explication dans l'infobulle.
- Panneaux Précontrôle, Édition et Couleur : les textes des boutons passent à la ligne au lieu d'être coupés ; les onglets s'étendent sur plusieurs lignes au lieu de disparaître derrière des flèches ; listes et tableaux coupent leur texte. Les compteurs des onglets, p. ex. « Texte (12) », continuent de se mettre à jour.
## 1.19.4

- Passermark fournit désormais ses propres polices : Inter pour l'interface et JetBrains Mono pour les mesures et les formats. L'apparence ne dépend plus des polices installées sur la machine.
## 1.19.3

### Refonte de la fenêtre principale
- Nouvel aspect avec barre de titre propre (en option) : les onglets se trouvent dans la bordure en haut à droite, la boîte à outils en bas à gauche de la zone de page, repliable avec une flèche, son état mémorisé d'un démarrage à l'autre. Les groupes de la barre d'outils s'expliquent par des info-bulles ; un clic sur la bordure vide va à la fenêtre derrière. Avec le cadre système, tout reste comme avant.
- Recherche de mises à jour dans le menu Aide (« Nach Aktualisierungen suchen … ») : l'icône tourne pendant la recherche et affiche un point d'exclamation rouge quand une nouvelle version est disponible. Les pré-versions n'apparaissent qu'avec le réglage d'administration. Nouvelle icône du programme.
## 1.18.19 – 1.18.37

### Nouvelles vues : double page et grille
- Double page comme un livre ouvert (page 1 seule à droite, puis 2|3, 4|5 …) et une grille de 2, 3 ou 4 colonnes pour un aperçu.
- Choix via le nouveau bouton à côté du zoom et dans Affichage → Disposition des pages ; raccourcis Ctrl+4 page simple, Ctrl+5 continu, Ctrl+6 double page, Ctrl+7 grille. Ctrl+4 sélectionne désormais la page simple au lieu de l'activer/désactiver.
- Ajuster à la largeur / à la page s'adapte à la disposition ; un zoom fixe est conservé en tournant les pages et en changeant de mode.
- La vue page simple a désormais une barre de défilement pour tout le document ; la faire glisser feuillette les pages.

### Corrections
- Plantage lors du téléchargement d'une police libre.
- Vérification du document : les polices et transparences dans les objets incorporés manquaient parfois, avec des résultats variables d'une exécution à l'autre ; ces constats peuvent désormais apparaître là où ils manquaient.
- Saut vers une autre page pendant l'édition lorsque le champ du numéro de page avait pris le focus sans qu'on s'en aperçoive.
- Un paramètre d'administration au mauvais type donne désormais un message clair au lieu d'une erreur de programme.
- Les erreurs non interceptées sont consignées comme note, sans message de plantage au démarrage suivant ; si le processus de rendu meurt, sa dernière sortie figure dans le journal.
- « Paysage »/« Portrait » dans la ligne d'info de l'aperçu suit désormais la langue de l'interface.
- L'épreuvage (soft proof) rend le texte nettement plus lisse.

### Interne
- Nettoyage du code : longues fonctions scindées, commentaires et docstrings en anglais, toutes les couleurs de l'interface dans un module de thème, exceptions interceptées classées, et le module de visionneuse scindé en parties vue et fenêtre principale. Aucun autre changement de comportement.
## 1.18.18

### Fenêtre propre pour l'impression de plans et posters
- Plans et posters ouvrent chacun leur propre fenêtre, avec réduire/agrandir et leur propre entrée dans la barre des tâches. Si elle est déjà ouverte, un second appel la ramène seulement au premier plan. Le programme ne se termine que lorsque la dernière fenêtre est fermée.
- Plus de transfert : le document ouvert dans la fenêtre principale ne passe plus dans l'impression de plans ou posters. Les fichiers n'entrent plus que par « ajouter ... », en les glissant, ou au démarrage.
- `passermark --plan [fichiers]` et `--poster [fichiers]` n'ouvrent que cette fenêtre ; si Passermark tourne déjà, les fichiers vont dans la fenêtre ouverte. Sous Windows l'installateur crée deux entrées dans le menu Démarrer, sous Linux il y a deux actions rapides dans l'entrée du programme ; l'AppImage les reprend automatiquement.
- Après l'impression, la fenêtre reste ouverte au lieu de se fermer : la liste est vidée, les réglages reviennent au standard, l'impression est dans l'historique. Échap ne ferme plus la fenêtre, pour ne pas perdre une liste pleine par inadvertance.

### Impression de production et de qualité
- La fenêtre a un nouveau commutateur « Qualité ». Les plans démarrent en impression de production (le niveau de qualité le plus bas du pilote), les posters en impression de qualité (le niveau le plus haut).
- Une matière de la même catégorie avec sa propre qualité prime, de même qu'une option du pilote réglée à la main.
- Les niveaux sont ordonnés par leurs noms (brouillon/rapide jusqu'à haute/meilleure), par des valeurs en dpi ou via 3/4/5 avec IPP. S'ils ne sont pas classables, la valeur du pilote reste.
- L'option de qualité est désormais aussi reconnue par son nom affiché, p. ex. « Qualité d'impression » ; la simulation avec `--dry-run` montre si le pilote en propose une.
- Pour la CLI et les enchaînements, le réglage s'appelle `quality_mode` (`production` ou `quality`).
## 1.18.17

### Historique des dernières impressions dans Plan & Poster
- Chaque impression est enregistrée : fichiers, quantités, orientation par fichier, imprimante et tous les réglages. Les PDF sont sauvegardés avec, donc une impression antérieure s'ouvre même si l'original a disparu ou été déplacé. Au plus les 50 dernières impressions sont conservées, les plus anciennes disparaissent d'elles-mêmes.
- Rouvrir : dans le dialogue via le nouveau bouton « Historique » ou dans le menu principal sous « Plan & Poster -> Dernières impressions ». La liste actuelle du dialogue est remplacée par l'impression antérieure.
- « Nettoyer l'historique ... » se trouve dans le dialogue et dans le menu ; il demande avant de supprimer et montre le nombre et la place nécessaire.
- Après une impression, le dialogue revient à votre standard comme d'habitude. Mais si vous ouvrez une impression antérieure et fermez sans imprimer, il retient ses réglages comme derniers utilisés.

## 1.18.16

### Type de média pour les posters
- Si l'appareil signale un média pour le rouleau et qu'il n'y a pas de type de média correspondant dans le pilote, Passermark n'exige plus de média précis. C'est « Auto » ou la valeur par défaut du pilote qui part, plus jamais le type de média du matériau – l'appareil prend alors simplement le rouleau choisi. (Ferme le trou du correctif de 1.18.15 pour les appareils qui signalent leurs propres noms de médias absents du pilote ; certains pilotes IPP signalent le rouleau avec un tel nom et avant, l'appareil attendait encore un média non chargé.)

### La simulation montre ce qui va à l'appareil
- `passermark-cli plan`/`poster ... --dry-run --json` montre désormais par travail `options` (toutes les valeurs du pilote, exactement comme elles seraient envoyées) et `roll_media` (ce que l'appareil signale pour le rouleau). Avant, cela ne se voyait pas dans la simulation.
## 1.18.15

### Impression de posters : le média doit correspondre à l'appareil
- Si l'appareil signale le média du rouleau chargé, le travail exige désormais exactement celui-là. Avant, le type de média du matériau accompagnait le travail (import, à la main) – s'il ne correspondait pas au nom sur l'appareil, l'appareil attendait un média qui n'est pas chargé. Les plans n'étaient pas concernés (sans matériau).

### Impression de plans et posters : retour au standard après l'impression
- Après l'impression, la prochaine ouverture montre de nouveau les réglages standard ; seule l'imprimante reste telle quelle. Fermer sans imprimer mémorise les réglages comme avant.
- « Enregistrer comme standard » fixe son propre standard – par impression de plan et de poster, sans les écarts de plans individuels ; les exemplaires sont toujours 1.
- « Standard » réinitialise immédiatement tous les champs.

## 1.18.14

### Pipette à couleur
- Nouveau dans le menu « Couleur », comme bouton en préparation d'impression et en édition, et avec Ctrl+Maj+C : un clic sur la page ouvre une petite fenêtre.
- « Objet » : texte, surface, contour, image (avec taille en pixels et ppp) ou papier.
- « Dans le PDF » : la couleur telle qu'elle s'y trouve – CMJN avec couverture totale, RVB avec code hexadécimal, gris, couleur directe avec nom et valeur de teinte, pour les images la valeur du pixel.
- « À l'impression » : C, M, J et N en pourcentage plus la couverture totale, calculés avec la condition d'impression choisie en haut de la fenêtre (comme dans le contrôle couleur). Pour le RVB, cela montre le CMJN qui en sort. Une valeur au-dessus de la limite passe en rouge.
- « Reprendre en CMJN » / « Reprendre en RVB » : la couleur est ensuite déjà saisie sous Édition -> « Couleur ... ». « Copier » met toutes les valeurs dans le presse-papiers en texte.
- Échap ferme la pipette ; on se retrouve ensuite dans le mode précédent.

### Déplacement dans le mode édition
- La fenêtre d'édition a une nouvelle section « Déplacer ».
- « Magnétisme » : les bords et le centre de la sélection s'aimantent au bord de la page, au format final, au fond perdu, au centre de la page, aux autres objets et à la grille pendant le déplacement ; un guide en pointillés montre où. Avec Maj enfoncée, on déplace librement.
- « Grille » : largeur en mm, mesurée depuis le coin supérieur gauche de la page ; 0 désactive la grille.
- Les « règles » s'allument automatiquement en mode édition et peuvent y être désactivées.
- La barre d'état affiche le décalage et la position gauche et haut en mm pendant le déplacement.
- « Pas à pas » : saisir une valeur en mm, pt ou px, puis déplacer avec les boutons <- -> ^ v ou les flèches ; Maj déplace dix fois plus. Cela vaut pour le texte, les objets et les calques, aussi avec la vue pivotée. « px » vaut ici 1/72 de pouce, donc autant que pt.
## 1.18.13

### Édition d'objets : plus de perte de texte
- « Supprimer l'objet » et « Mettre à l'échelle/Déplacer » réécrivaient jusqu'ici la page entière – avec certains PDF, du texte se perdait en cours de route. Désormais seul l'objet choisi est modifié dans le contenu de la page ; le reste reste intact. Le résultat est identique au pixel près à l'ancien chemin, juste sans perte de texte.

### Impression sans marge
- Dans le dialogue d'impression, une ligne nouvelle figure sous le format papier : « Marge : ☐ Imprimer sans marge ». Elle n'apparaît que pour les appareils dont le pilote le propose – peu importe comment le pilote le résout : en variante de papier propre (sous Windows aussi), en option propre du pilote ou, pour les files IPP sans PPD, via marge 0.
- Si le pilote propose un réglage de la distance de dépassement de l'image sur le bord, il se trouve juste à côté.
- PDF avec fond perdu : le format final tombe exactement sur la feuille, le vrai fond perdu passe par le bord ; l'extension peut alors aller au plus petit cran. Sans fond perdu, la page remplit simplement toute la feuille.
- Formats sans variante sans marge : la case est verrouillée, avec un avis. En passant à un format qui la propose, sans marge reste activé.
- Dans les enchaînements : `borderless: true` à l'étape d'impression. `passermark-cli caps IMPRIMANTE` montre sous borderless ce que propose ton appareil.

### Vérification du document
- L'avertissement sur les filets (plus fins que 0,1 mm) est de retour – il manquait par erreur depuis 1.18.2.
## 1.18.12

### Données variables : champs image
- Nouveau bouton « + Image » – le contenu est le chemin vers le fichier image, le plus souvent d'une colonne comme `{{photo}}`. La colonne adaptée (image, photo, logo, fichier …) est devinée à la création du champ.
- Chemins : absolus ou relatifs au dossier du CSV ; `\` fonctionne comme `/`, la casse n'a pas d'importance. Si l'extension manque, la recherche se fait seule – `.png`, `.jpg`, `.tif`, `.pdf` et d'autres.
- Formats : PNG, JPG, TIFF (CMYK aussi), BMP, GIF, WebP et PDF (première page). Les images PDF restent vectorielles, les JPG entrent inchangés dans le PDF, les photos de portable stockées en portrait sont remises droites, et une image utilisée plusieurs fois n'est stockée qu'une fois dans le PDF.
- Ajustement : ajuster, remplir (le dépassement est rogné) ou déformer ; alignement et rotation comme pour les champs texte.
- Image de repli : entre en jeu quand la colonne est vide ou que le fichier manque ou est corrompu. Sans repli, un champ vide reste vide.
- « Vérifier les données » signale avec la ligne dans le CSV : images manquantes ou illisibles (sans repli la génération s'interrompt, avec repli ce n'est qu'un avis), où un repli a été utilisé, champs image vides et résolution trop faible – en dessous de 150 ppi à la taille d'impression.
- Dans les enchaînements et en ligne de commande : `kind: image`, avec `fit` et `fallback` – voir docs/cli-api.md.

### Traductions
- Ajoutés : deux textes manquants depuis 1.18.10/11 (le message « imprimante introuvable » et l'avis sur « Incorporer seulement »).

## 1.18.11

### Matières d'impression : parcours couleur, origine et import
- Nouvelle colonne « Couleur » par matière avec trois parcours : **Convertir** – Passermark convertit vers le profil, par défaut et comme auparavant. **Incorporer seulement** – rien n'est converti ; le profil de la matière, sinon celui de l'imprimante, part comme intent de sortie, appliqué par l'appareil ou le RIP. **Aucun** – le fichier sort inchangé.
- Chaque matière affiche la source, la date et « vérifié » : créée à la main, reprise de l'appareil ou importée, avec la date du dernier changement. Ce qui est repris reste non vérifié jusqu'à ce que tu le cochies – la liste affiche alors ⚠ « non vérifié », le dialogue donne un avis.
- **« Reprendre de l'appareil »** crée comme matières les médias annoncés – chargés et du catalogue – ; ensuite ils n'apparaissent plus deux fois dans la liste.
- **« Importer … »** reprend des matières depuis CSV (séparateur point-virgule, virgule ou tabulation) ou JSON. Les colonnes sont reconnues par leur nom, p. ex. Nom/Matière, grammage/gsm, type de média, qualité et profil ; les noms identiques sont ignorés.
- Ligne de commande : `passermark-cli materials list` et `materials import FICHIER [--printer IMPRIMANTE] [--dry-run]`.
- Corrigé : les notes et les valeurs de coupe se perdaient lors de l'enregistrement dans le dialogue des matières.

## 1.18.10

### Journaux d'erreurs désactivables
- Dans Fichier → Réglages se trouve le nouveau groupe « Journaux d'erreurs » – activé par défaut.
- Désactivé signifie : pas de fichier journal, pas de fenêtre en cas d'erreur inattendue ou après un plantage, pas de liste de saccades. Valable à partir du prochain démarrage.

### Vérification des données variables
- La fenêtre des données variables a le nouveau bouton « Vérifier les données ». Avant « Générer » la vérification s'exécute automatiquement et demande en cas de constats « Générer quand même ? ».
- Sont vérifiés : texte trop long ou trop haut pour son champ, mesuré avec la police du champ ; colonnes vides ; marqueurs qui n'existent ni comme colonne ni comme variable ; EAN-13 non valides et codes sans contenu.
- Chaque constat s'affiche avec sa ligne dans le CSV, p. ex. « Ligne 3 · Champ 1 : texte trop long : 95,5 mm de large, champ 50 mm ».
- Dans un enchaînement ou en ligne de commande, le résultat apparaît comme avis. En cas de codes non valides, l'exécution s'interrompt maintenant avec la liste complète, auparavant seulement avec la première erreur.

### Format contre l'appareil
- La vérification du document compare les pages aux formats papier de l'imprimante par défaut. Le constat s'appelle « Imprimante ».
- Si le pilote prend en charge les formats spéciaux, ce n'est qu'un avis. Les appareils à rouleaux signalent quand une page est plus large que chaque rouleau.
- En ligne de commande via `passermark-cli inspect FICHIER.pdf --check --printer IMPRIMANTE`.

## 1.18.9

### Journal d'impression : variables de commande
- Pour une impression depuis un enchaînement – plans et posters compris – le journal d'impression consigne désormais aussi « vars » : order, item, qty, product et shop, tels qu'ils sont transmis.
- Seules ces cinq valeurs sont consignées, en texte brut de 120 caractères au maximum. Nom du client, adresse e-mail et meta_… n'entrent jamais dans le journal.
- printlog.csv a deux nouvelles colonnes : order et item. Sur un CSV existant, seule la ligne d'en-tête est complétée ; les anciennes lignes restent inchangées.
- Les impressions sans enchaînement restent comme avant – pas de vars là-bas.
- Ligne de commande : passermark-cli run reçoit les valeurs comme --var order=… --var item=… --var qty=… --var product=…, éventuellement aussi --var shop=….

## 1.18.8

### Liste des matières : catalogue des médias de l'appareil
- Lors de l'interrogation des rouleaux, Passermark lit désormais aussi le catalogue complet des médias de l'appareil (IPP media-col-database).
- Dans la liste des matières, les médias chargés figurent comme « (appareil) » et tous les autres créés comme « (appareil, non chargé) » – ensuite viennent vos propres matières.
- Si vous choisissez un média non chargé, Passermark envoie son type de média au pilote. Le dialogue signale qu'il est créé sur l'appareil mais non chargé – charger le rouleau ou en choisir un autre.
- `passermark-cli rolls IMPRIMANTE` affiche la liste sous « Créé sur l'appareil, non chargé : » – avec `--json` comme `catalog`.
- Limitation : le catalogue n'est disponible que par IPP. Les appareils qui ne parlent que SNMP ne signalent que les rouleaux chargés.

## 1.18.7

### Réglages par plan
- Avec des plans ou posters individuels sélectionnés, les changements ne s'appliquent qu'à eux : matière, rouleau, position sur le rouleau, rotation, zone d'impression, marge, mise à l'échelle et bandes de remplissage.
- Sans rien ou avec tout sélectionné, ils valent pour tous. Au-dessus des réglages s'affiche quand seule la sélection est concernée ; dans la liste, les plans avec écarts affichent ✎ avec ce qui diffère (p. ex. « ✎ 200 % · papier poster mat 180 g »).
- Un plan avec sa propre matière ou son propre rouleau est placé à part.
- Mise à l'échelle : en pourcentage, « chant court à … mm » ou « chant long à … mm » – l'autre chant suit proportionnellement.

### Matières
- Les médias des rouleaux chargés figurent maintenant automatiquement dans la liste, marqués « (appareil) » ; vos propres matières s'y ajoutent.
- Une matière de l'appareil choisit exactement le rouleau avec ce média.
- « Type de média » disparaît du dialogue.

### Envoi
- « Un travail, une feuille par exemplaire » est le nouveau standard. Au choix : un travail propre par exemplaire ou un nombre de copies.

### Aperçu et simulation
- Sous la liste, chaque feuille imprimée est rendue en petit, avec taille, rouleau et « ×3 ✂ » – aussi pour les plans et posters de plusieurs pages.
- Dans la simulation, la ligne de coupe figure maintenant aussi dans la sortie texte.

### Ligne de commande et journal d'impression
- `--copies-mode sheets|jobs|count` ; `scale_mode`/`scale_mm` pour la mise à l'échelle ; `overrides` par numéro de page pour les écarts de plans individuels.
- Le journal d'impression enregistre les écarts – la réimpression sort identique.

## 1.18.5

### Impression de plans et de posters : découpe automatique
- L'impression de plans et de posters n'était pas découpée automatiquement malgré le bon réglage – l'erreur est corrigée.

## 1.18.6

### Reconnaissance des rouleaux améliorée
- La reconnaissance des rouleaux est améliorée – les rouleaux lus depuis l'appareil sont reconnus de façon plus fiable.

## 1.18.4

### Dossier d'impression partagé
- Une seule mise en œuvre dans l'assistant root (`passermark-admin shared-folder`) : elle crée le groupe et le dossier, applique `root:passermark` avec 2775 et l'ACL par défaut, et ajoute les utilisateurs au groupe. Les liens symboliques sont refusés pour des raisons de sécurité.
- La mise en place passe par trois voies : install.sh (ajoute le paquet `acl`, l'utilisateur qui installe et le compte de service `passermark`), Administration → Général → « Mettre en place le dossier d'impression partagé … » (demande de mot de passe, avec affichage d'état, fonctionne aussi dans l'AppImage), et `passermark-cli shared-folder [--user NAME] [--status]`.
- Sans `acl`, un fichier créé par un autre programme avec une umask stricte reçoit bien le groupe mais n'est pas inscriptible pour lui — voilà pourquoi `acl` figure maintenant dans install.sh.
- Le setup Windows crée les trois sous-dossiers (`hotfolder`, `ausgabe`, `archiv`) avec le droit Modifier pour les utilisateurs ; le reste de ProgramData, il le laisse aux administrateurs — les préréglages admin, les profils de couleurs et les enchaînements s'y trouvent.
- Le service de surveillance tourne avec `UMask=0007` ; `serve --init --system` crée le dossier d'exemple sous `/srv/passermark/hotfolder/beispiel`.
- `serve --check` et les dossiers de sortie de l'impression de plans signalent les dossiers sous `/home` ; le choix du dossier démarre dans le dossier de dépôt partagé.
- Le manuel (docs/cli-api.md) y consacre sa propre section.
- Volontairement absent : au premier démarrage de l'AppImage, Passermark ne demande pas le dossier de lui-même — ce serait pénible sur chaque poste de travail. La mise en place passe par le bouton dans l'administration.

## 1.18.3

### Journal d'impression : pages envoyées (out_pages)
- Passermark écrit maintenant `out_pages` dans le journal : les pages envoyées par exemplaire.
- Avec le recto verso et les exemplaires, cela donne les feuilles – quel que soit le traitement des pages.
- Dans les anciennes entrées du journal, la valeur manque.
- Le manuel est complété.

## 1.18.2

### Prévol : cases de page, fond perdu, protection, PDF/X, champs de formulaire
- **Cases de page :** `UserUnit ≠ 1` est une erreur ; une CropBox plus petite que la MediaBox ou en dehors l'est aussi (le cas ColorWave) ; une TrimBox hors de la zone visible ou plus grande que la BleedBox ; pages tournées et formats mixtes comme simple avis.
- **Fond perdu :** quand le contenu va jusqu'au bord du format final, mais que la page a moins de 2 mm de fond perdu, un constat apparaît. Le contrôle se fait sur un aperçu grossier – les plans sans fond perdu restent propres ; il ne signale que si le contenu atteint vraiment le bord.
- **Protection :** « impression interdite » est une erreur ; seule la basse résolution est un avertissement.
- **PDF/X :** le fichier se dit PDF/X mais n'a pas d'output intent pour ça ; un output intent sans profil intégré ; des pages sans TrimBox.
- **Champs de formulaire :** le contrôle indique combien ne sont pas imprimés. Passermark imprime de toute façon les valeurs de formulaire à sa propre impression – l'avertissement ne vient que si un champ n'est vraiment pas imprimé ; l'avis sur NeedAppearances concerne la transmission et les dossiers de dépôt.
- **Pages vides** sont signalées.
- Les formats mixtes ne sont qu'un avis, pas un avertissement – pour des jeux de plans, des formats différents sont normaux.
- Le rapport de contrôle liste désormais les cases de page et le fond perdu de la première page.
- **Pour les enchaînements**, deux nouvelles valeurs de contrôle : `blank_pages` et `print_allowed`.

### Ligne de commande : plan
- `passermark-cli plan` accepte maintenant `--roll` (alimentation, nom sur l'appareil ou largeur, p. ex. `--roll 914`), `--align center|left|right` et `--no-split`.

### Manuel
- Le manuel (docs/cli-api.md) est complété en allemand et en anglais : impression de plans et de posters (rouleau fixe, matière par nom, position sur le rouleau, un travail par exemplaire, valeurs par défaut des posters), une nouvelle section sur le contrôle et deux exemples.

## 1.18.1

### Message pendant la lecture des rouleaux
- Le message se trouve maintenant sur sa propre ligne sous la barre d'imprimante – plus entre le choix de l'imprimante et les boutons.
- Il fait au plus 3 lignes de haut, au-delà ça défile ; sélectionner le texte et le copier avec Ctrl+C fonctionne.
- Le message de la fenêtre « Rouleaux … » (jusqu'à 5 lignes, résultat de « vérifier l'appareil » inclus) et les avertissements sous « mètres linéaires par rouleau » (jusqu'à 4 lignes) fonctionnent désormais de la même façon.

### Responsive
- Les noms longs de rouleaux, matières et imprimantes n'élargissent plus les listes de sélection : ils sont raccourcis, et dépliés on voit le texte entier.
- Quand la place manque, un champ des réglages passe sous son étiquette au lieu de chevaucher son voisin.
- La colonne de droite avec les mètres linéaires et les réglages défile ; la ligne de séparation entre la liste des plans et les réglages se déplace, aucun côté ne se referme complètement.
- La fenêtre se réduit jusqu'à 640 × 420.

## 1.18.0

### Espace de travail « Plan & Poster »
- Un nouvel espace de travail pour l'impression de plans et de posters – aussi comme étape d'enchaînement et via `passermark-cli plan` et `passermark-cli poster`. Avec `--dry-run`, seul le calcul des mètres linéaires est fait.

### Rouleaux lus depuis l'appareil
- Via IPP, sinon via SNMP ; SNMP essaie v2c et retombe sur v1. Les alimentations de type « other » avec une largeur comptent comme rouleau ; la communauté se règle par appareil.
- Les Roland sont interrogés à part ; sinon on saisit les rouleaux à la main.
- Sous Windows, l'adresse de l'appareil vient du port (port IP, TCP/IP ou WSD), ou se saisit à la main.
- « Vérifier l'appareil » (probe) interroge les ports, l'IPP et le SNMP et enregistre tout dans un rapport JSON. Il ne fait que lire, rien n'est imprimé.

### Zone d'impression
- Avec deux lignes extérieures, on rogne sur la ligne extérieure ; sinon le contenu reçoit une marge de 5 mm – remplaçable par plan.

### Choix du rouleau
- Automatique : le rouleau le plus étroit qui convient, choisi selon le grammage du papier du plan ou la matière – les matières maintenant aussi par le nom.
- Fixe : chaque rouleau lu est sélectionnable, même sans matière enregistrée.
- Le type de média du rouleau est transmis au pilote.
- Position sur le rouleau : centré ou au bord (à gauche ou à droite) ; la page imprimée est toujours aussi large que le rouleau. Pour un plan, « au bord » par défaut ; pour un poster, « centré ».

### Exemplaires et mètres linéaires
- Triés ou non triés, selon la liste ou selon la largeur du rouleau. « Couper individuellement » par défaut : chaque exemplaire devient un travail à part (1/3, 2/3 …).
- Mètres linéaires en direct par rouleau, avertissement quand la longueur restante ne suffit pas – et ils sont consignés dans le journal d'impression.

### Outils plans
- Mise à l'échelle, rotation, bandes de remplissage (miroir, vides ou d'une seule couleur), marques de coupe, relevage des filets, repères de pli selon DIN 824.

### Outils posters
- Côte à côte sur le rouleau en option, désormais désactivé par défaut.
- Ce qui est plus large que le rouleau est rogné ou découpé en bandes avec chevauchement.
- Ourlet, marques d'œillets, CutContour et repères de repérage pour le print & cut avec la Roland.

### Matières pour Plan & Poster
- Impression de plans ou impression qualité ; par matière grammage, type de média, qualité, quantité d'encre et profil. Enregistrées par utilisateur, avec les valeurs par défaut de l'admin.

### Divers
- Sortie vers dossier de dépôt (hotfolder), p. ex. pour VersaWorks.
- Messages d'erreur plus clairs quand l'appareil n'est pas trouvé.

## 1.17.1

### Fusion par clic droit (Windows)
- L'Explorateur démarre un processus Passermark par fichier sélectionné (MultiSelectModel=Player). Sans instance en cours, plusieurs d'entre eux devenaient serveurs en même temps, car sous Windows, `listen()` n'échoue pas quand quelqu'un écoute déjà sur le nom – chaque processus ne recevait qu'une partie des fichiers. À partir de la troisième ou sixième tentative, ça marchait, parce qu'une instance était déjà ouverte.
- Il y a maintenant un verrou au démarrage (un named mutex sous Windows, sinon `flock`), avant même le chargement de Qt : exactement un processus devient l'instance principale ; les autres attendent et lui transmettent leurs fichiers.
- En plus, le démarrage sous Windows vérifie avant `listen()` si un serveur tourne déjà. Les fichiers ne sont collectés que lorsque la boucle d'événements tourne.
- Testé avec 10 processus démarrés en parallèle sous Linux : un serveur, tous les fichiers dedans. La partie mutex pour Windows n'est pas testée.

### Insérer une page blanche
- Dans le menu contextuel du panneau latéral des pages et dans le menu Pages : « Insérer une page blanche – avant la sélection » et « Insérer une page blanche – après la sélection » (Ctrl+Alt+I).
- La nouvelle page reprend le format, la rotation et la boîte trim/bleed de la page voisine. Traduit dans toutes les langues.

### Saccades
- La protection contre la molette (champs combo, spin et slider) tournait comme un filtre sur chaque événement de l'app – presque toutes les 0,4–0,5 s à l'ouverture des onglets et fenêtres venaient de là. Désormais, le `wheelEvent` de ces champs est remplacé directement ; au démarrage, Passermark vérifie que ça marche et retombe sinon sur l'ancien filtre.
- Le dialogue de pilote (4–6 s) n'était pas un vrai blocage, mais le dialogue Windows ouvert ; il n'est plus journalisé.
- Pendant la rastérisation à l'impression (2–5,7 s), la fenêtre continue de se dessiner entre les bandes – l'impression n'en est pas plus rapide.
- `load_settings` ne relit le fichier que s'il a changé.
- Première fenêtre : le prévol ne charge urllib/SSL que lorsque c'est nécessaire.
- Pas attaqué (exigerait un passage dans un thread ou un processus en arrière-plan) : `get_page` dans `page_doc_bleeds` (1–1,5 s), `paintEvent` et l'appel d'analyse du prévol dans le panneau d'édition.

### CLI : plantage sur des caractères que la console ne sait pas afficher
- Les rapports de plantage (« → », cp1252) venaient encore de 1.10.4 – `emit` était déjà corrigé. Toutes les sorties CLI sont maintenant protégées : les caractères que la console ne peut pas afficher sont remplacés au lieu de faire planter le programme.

## 1.17.0

### Menu Couleur
- Un nouveau menu principal **Couleur** (entre Manipulation de document et Affichage) rassemble tout ce qui touche à la couleur : contrôle couleur, épreuvage (Softproof) (Ctrl+Y, réglé comme avant avec Ctrl+Maj+Y), export pour l'imprimeur, conversion CMYK, papiers et mesures, obtenir les profils standard et le mini-guide « La gestion de couleur en bref ».
- Les mêmes fonctions en boutons dans la barre d'outils de l'espace de travail de préparation d'impression.
- L'épreuvage passe du menu Affichage au menu Couleur ; Ctrl+Y ne change pas.
- S'il manque ArgyllCMS (spotread) pour mesurer, le menu Aide montre un lien avec une aide d'installation.

### Contrôle couleur (Ctrl+Maj+F)
- Un panneau latéral comme le prévol, mais pour le papier : en haut, choix de la condition d'impression (matière ou profil système) ; en dessous apparaît ce que contient le document – images RVB par page, plus forte couverture d'encre par page, tons directs et l'output intent présent. Pour la condition d'impression : le profil ou la matière et le ΔE2000 par rapport au blanc de papier.
- Les constats sont en clair, chacun avec son bouton : convertir, intégrer l'output intent, reséparer, mesurer le papier, obtenir des profils adaptés ou contrôle du document. Les constats sont cliquables comme dans le prévol (◀ ▶, cadre rouge).
- Sont contrôlés : présence de RVB ; couverture d'encre au-delà de la limite du profil ; output intent manquant ou ne correspondant pas à la condition d'impression ; tons directs présents (simple avis).

### Export pour l'imprimeur
- Un assistant en quatre étapes : choisir la condition d'impression (matière ou profil système), convertir selon la recommandation, contrôler (avant et après), enregistrer.
- Le profil ICC est toujours intégré comme output intent.
- Si le fichier contient du RVB, Passermark demande toujours : convertir, ou le laisser avec son profil ? Pas de présélection.
- En option, Passermark crée un paquet `…_Druckerei.zip` : le PDF, les profils ICC utilisés et un rapport (condition d'impression, intent, blanc de papier, avertissements).
- Le résultat est propre à PDF/X-4 selon les règles de Passermark : RVB réglé, output intent en place, couverture d'encre dans la limite. Le fichier n'est pas marqué PDF/X-4 et n'est pas validé.
- Volontairement absent : une comparaison avant/après dans l'assistant – le résultat se regarde avec « Ouvrir dans Passermark ».

### CLI : press
- `passermark-cli press entree.pdf sortie.pdf` fait aussi l'export pour l'imprimeur dans les enchaînements et les watchers : condition d'impression, conversion selon la recommandation, output intent toujours intégré.
- Si le fichier contient du RVB et que `rgb` n'est pas réglé, le travail s'arrête au lieu de deviner.
- Le manuel CLI a sa propre section sur press.

### Papiers et mesures
- Des matières personnelles sans droits d'administration : elles vivent dans `~/.config/passermark/materials.json` et sont enregistrées immédiatement. Les matières de l'administration restent ; les deux apparaissent partout.
- Le bouton « Mesurer le papier … » crée le papier et lance la mesure directement. « Rechercher l'appareil » trouve l'appareil X-Rite via ArgyllCMS (spotread) ; s'il manque ArgyllCMS, une aide d'installation s'affiche (paquet Linux, téléchargement Windows).
- Des infobulles expliquent le blanc de papier, le ΔE, le rendu (intent) et l'output intent.
- Dans le dialogue d'admin, la liste des matières vide explique maintenant les quatre étapes (créer le papier, mesurer le blanc de papier, attribuer un profil, le choisir), au lieu d'être grisée sans rien dire.
- Volontairement toujours absent : créer ses propres profils à partir d'une charte de test.

### Profils standard
- « Obtenir les profils standard » charge PSO Coated v3, PSO Uncoated v3 (FOGRA52), FOGRA39/47, SC-B, GRACoL et SWOP depuis registry.color.org dans son propre dossier ICC.
- Ils ne sont pas fournis : selon le registre, les profils ECI ne peuvent être transmis qu'avec l'autorisation de l'ECI – les utiliser et les intégrer est libre.
- Les suggestions de profils montrent aussi des profils standard pas encore installés ; « Reprendre » les récupère et les attribue.

## 1.16.5

### Enchaînements : conditions
- **« if » à chaque étape :** une étape ne s'exécute que si sa condition est remplie.
- **Embranchements :** `{"choose": [{"if": …, "steps": […]}, {"else": …}]}` exécute exactement la branche dont la condition est vraie.
- **« fail » et « stop » :** fail rejette le fichier (code de sortie 1, code d'erreur `rejected`), stop termine l'enchaînement sans erreur. Les deux peuvent donner un message, avec `${pages}`, `${format}` etc.
- `check` signale les fautes de frappe dans une condition, avec la position exacte.
- Vérifiable : nombre de pages, format, dimensions, débord, taille du fichier, nom du fichier, erreurs et avertissements du prévol, RVB, tons directs, polices manquantes, transparence, calques et `var.NAME`.

### serve : --init et fichiers rejetés
- `passermark-cli serve --init` (ou `--init --system`, pour tous) crée un modèle `watch.json`, un enchaînement d'exemple et le dossier `hotfolder/beispiel`. Rien de ce qui existe déjà n'est jamais écrasé.
- La surveillance dépose les fichiers rejetés par une condition dans `failed/`, avec le journal à côté.
- Le script d'installation Linux et le programme d'installation Windows lancent une fois `serve --init --system` après l'installation, s'il n'y a encore rien.

### Poses (step & repeat) : étape 2 à l'impression directe
- Le second montage (étape 2) s'applique désormais aussi à l'impression directe depuis le dialogue d'impression – pas seulement avec `passermark-cli impose`. Neuf cartes de visite sur un demi-SRA3, montées deux fois, arrivent ainsi aussi sur un SRA3.

### Prévol : constats cliquables
- Chaque constat nomme sa position en toutes lettres (« page 2 – en bas à droite, 40 × 20 mm »).
- Un clic y saute et encadre l'endroit en rouge ; ◀ ▶ fait défiler les constats.

### Journal d'impression
- À activer par utilisateur dans les réglages, ou à imposer par l'admin (`print_log` : `force`, `dir`, `keep_days`).
- Chaque travail écrit un JSON avec les réglages exacts, plus un `printlog.csv`. Dossier par défaut : `printlog`.
- `passermark-cli reprint <log.json>` réimprime le travail. Si l'original a changé entre-temps, un avertissement s'affiche.

### Softproof
- Dans la vue : Affichage → Softproof (Ctrl+Y), ou avec le bouton de la barre d'outils. Réglage avec Ctrl+Maj+Y ; les changements s'appliquent immédiatement et le réglage est mémorisé.
- La condition d'impression est une matière (par imprimante), un profil de l'administration ou un profil CMYK du système. S'ajoutent le rendu (intent) et la BPC.
- Au choix : simuler la couleur du papier, simuler l'encre noire d'impression, utiliser le blanc de papier mesuré de la matière.
- Avertissements pour la gamme (les couleurs non imprimables passent au magenta) et pour la couverture d'encre au-delà d'une limite réglable en %.
- Avec un profil CMYK et Ghostscript, la page est véritablement séparée, comme dans la conversion CMYK : le CMYK existant reste, le RVB et le gris sont convertis. Sans Ghostscript, ou avec un profil d'imprimante RVB, l'approximation se fait via l'image écran. En bas à droite, il est toujours indiqué ce qui est simulé.
### Matières
- Administration → nouvel onglet « Matières », enregistré avec des droits admin comme les profils.
- Par papier : nom, grammage, surface, rendu, notes et le profil par imprimante (ou pour toutes les imprimantes).
- Le grammage et la surface sont préremplis depuis le nom, p. ex. « ungestrichen 120 g ».
- Le blanc de papier de trois façons : avec l'appareil de mesure via ArgyllCMS (spotread), avec calibration et plusieurs mesures dont la moyenne est faite – la dispersion est affichée ; depuis un fichier de mesure (CGATS d'i1Profiler ou d'ArgyllCMS, le champ sans couleur est pris) ; ou à la main en L*a*b*.
- Les suggestions de profils classent les profils selon le ΔE2000 par rapport au blanc de papier, à surface et imprimante identiques, avec une note et une justification. « Reprendre » assigne le profil ; un profil système est importé au passage.
- Si rien ne convient bien, une indication apparaît, p. ex. FOGRA52 sur eci.org ou mesurer son propre profil.
- Quand un profil est supprimé, les matières perdent automatiquement cette attribution.
- Volontairement absent : créer un profil à partir d'une charte de test ; les matières en ligne de commande (l'impression continue avec le profil d'imprimante de l'administration).
- install.sh ajoute optionnellement argyll aux paquets apt (sinon pas d'appareil de mesure sous Linux).
### Matière dans le dialogue d'impression
- En choisissant une matière, le profil et le rendu sont réglés, et la valeur ΔE du blanc de papier au profil s'affiche. En changeant le profil à la main, la matière est désélectionnée de nouveau.
### Matière dans la conversion CMYK
- La matière règle le profil de destination et le rendu. La méthode est proposée selon le fichier : si le fichier a déjà été créé pour ce profil, le CMYK reste. S'il a été créé pour autre chose (p. ex. FOGRA39), tout est reséparé, avec ce profil source s'il est installé. L'aperçu couleur prend le blanc de papier mesuré.
## 1.15.1
### Poses (step & repeat) : rotation
- Si la grille ne tient pas entièrement sur la feuille dans aucune orientation, l'orientation avec le plus petit débord l'emporte désormais. Ce n'est qu'ensuite que « de préférence sans rotation » compte.
- Les données en portrait sont désormais pivotées et placées exactement comme les données en paysage.
- Modifié de la même façon à l'étape 2 et pour le cas où une pose ne tient même pas seule sur la feuille.
- Si tout tient, cela reste « sans rotation ». « Pivoter les poses : 0° » ou « 90° » force toujours la rotation.

### Formats de papier
- Les dimensions viennent désormais toujours d'abord de l'imprimante, dans cet ordre : `*PaperDimension`, sinon `<</PageSize[b h]>>` de la PPD, sinon du nom ou du texte affiché (p. ex. « 8K 270 x 390 mm ») – et seulement ensuite de la table.
- Une seule table de formats (papersizes.py) au lieu de trois. Nouveaux : SRA4, SRA2, SRA0–1, la série RA, A7–A10, ISO-B, C0–C10. Les valeurs existantes sont restées identiques.
- Une virgule à la place d'un point dans la PPD est reconnue : les dimensions sont quand même reprises, et c'est signalé.
- Quand la zone imprimable manque, Passermark prend les marges que l'imprimante a sur ses autres formats. Pour les formats sans marge, c'est la feuille entière.
- L'avertissement dans le dialogue d'impression nomme la cause et donne les lignes PPD prêtes avec les valeurs pt correctes.
- Les imprimantes IPP et Windows retombent sur le nom et la table quand le pilote ne dit rien ou signale 0 × 0.
- `caps --json` montre désormais d'où chaque format tire ses dimensions, et les éventuelles erreurs de PPD.

### Enregistrer en PDF
- Avec « Comme le document », plus de faux avertissement A4. SRA4 et SRA2 figurent désormais aussi dans la liste.

### JSON lisibles
- Les préréglages n'enregistrent plus que ce qui s'écarte de la valeur par défaut. Un préréglage de brochure devient p. ex. seulement `{"handling": "booklet", "sheet": "A3"}`.
- Dans le menu de la ligne de préréglage se trouve la case « Enregistrer tous les réglages ». Elle vaut pour tous les dialogues.
- `passermark-cli tidy fichier.json` raccourcit les préréglages et enchaînements existants. Avec `--print` il ne fait que montrer ; avec `--full` il réécrit un préréglage complètement.
- Deux choses que tidy ne raccourcit pas volontairement : les étapes d'enchaînement avec `preset` (une valeur par défaut peut y remplacer le préréglage exprès) et `layout` dans l'étape d'impression (les valeurs manquantes y viennent du réglage d'administration, pas de la valeur par défaut du programme).

## 1.15.0
### Dossiers de dépôt : passermark-cli serve (surveillance)
- `passermark-cli serve` surveille des dossiers et envoie chaque fichier dans l'enchaînement assigné. L'assignation est dans `watch.json` (prise depuis `--config`, sinon la vôtre, sinon celle pour tous).
- Après traitement, le résultat va dans `output/`, l'original dans `processed/` ; en cas d'erreur l'original va dans `failed/` avec un `.log` à côté. Chacun de ces réglages peut aussi valoir `""` (ne pas garder le résultat / supprimer l'original). Un enchaînement qui ne fait qu'imprimer ne garde aucun résultat par défaut.
- Fiable : un fichier n'est pris qu'après être resté `settle` secondes sans modification ; les fichiers à moitié copiés (`.part`, `.tmp`) ne sont jamais touchés. Chaque fichier est d'abord déplacé dans `.passermark/` – deux surveillances sur le même dossier ne traitent jamais deux fois le même fichier, et après un blocage les fichiers restés en plan reviennent au démarrage suivant. Les résultats ne retombent jamais dans le dossier d'entrée et ne sont jamais écrasés (`-1`, `-2` …).
- Options : `--check`, `--once` (code 1 si un fichier échoue), `--json`, `--quiet`, `--log`.
- En service : `linux/passermark-watch.service` avec un utilisateur propre sans droits (les étapes sont dans le fichier) ; pour Windows `windows/watch-task.ps1`, qui crée une tâche au démarrage du système.

### Dossiers d'enchaînements : ablaeufe → workflows
- Le dossier s'appelle désormais `workflows` ; un ancien dossier `ablaeufe` est renommé automatiquement au premier appel. Si les droits manquent, Passermark continue simplement de lire l'ancien dossier.
- **Dossiers d'enchaînements partagés :** nouveau dans l'administration sous Général → « Autres dossiers d'enchaînements », p. ex. un partage réseau. Ordre : propre → partagé → pour tous ; le premier enchaînement portant le nom l'emporte. Qui peut y déposer des enchaînements relève des droits du dossier (p. ex. un groupe avec droit d'écriture) – personne n'a besoin de droits admin pour cela. `workflows --dirs` montre de quel dossier (user / shared / system) vient un enchaînement.

### Étape d'impression
- **`"paper": "auto"` :** avec la gestion de pages « taille », l'étape d'impression choisit le papier adapté à la page, pour les brochures deux pages côte à côte (A5 → A4). Si l'imprimante n'a pas de papier adapté, une erreur liste les formats disponibles ; avec step & repeat ou poster, une erreur claire – le papier doit y être indiqué. Un `paper` vide fonctionne comme avant (papier par défaut de l'imprimante).

### Corrigé par la même occasion
- Les plages de pages hors document (p. ex. `pages: "1-2"` sur un PDF d'une page) donnent désormais « la page 2 n'existe pas … » au lieu de « list index out of range ».

## 1.14.2
### Fichier → Propriétés … (Ctrl+D)
- Cinq onglets :
  - **Fichier :** nom, dossier (« Ouvrir le dossier », « Copier le chemin »), taille, modifié le, état (enregistré / modifié / en mémoire uniquement / temporaire). Pour les documents fusionnés, convertis ou créés à partir d'images, « Créé à partir de : » avec les fichiers sources ; pour les résultats, « Résultat de … ».
  - **Document :** version PDF, titre, auteur, sujet, mots-clés, créé avec / PDF produit avec, créé le / modifié le ; chiffrement avec méthode, autorisations accordées et refusées ; profil de sortie (Output Intent), calques, champs de formulaire, commentaires et tampons, signets, pièces jointes, JavaScript, affichage web rapide.
  - **Pages :** tableau par page avec format, orientation, rotation, format final et fond perdu, et au-dessus un aperçu des formats.
  - **Polices :** nom, type, incorporée, sous-ensemble, pages. Les polices non incorporées sont surlignées en jaune.
  - **Contrôle :** erreurs, avertissements et notes avec les pages.
- La fenêtre s'ouvre immédiatement ; les données du document sont lues dans le processus d'analyse et arrivent juste après – le programme ne se fige pas, même avec de gros fichiers. Pour les documents modifiés, l'état actuel est affiché, pas le fichier sur le disque. Les données sont les mêmes que dans `passermark-cli inspect`, qui livre désormais aussi les données supplémentaires du document.

### Guide de la ligne de commande (Aide, allemand et anglais)
- Nouvelles sections sur les enchaînements (avec dossiers d'enchaînements), l'impression (avec finisseurs), `inspect` et l'interface pour les autres programmes ; ajoutés aussi : l'aperçu des commandes, de nouveaux conseils et le chapitre perspectives (surveillance, prévu pour 1.15).
- Tous les exemples tournent réellement comme tests, y compris les JSON d'enchaînement montrés ; seul l'exemple d'impression est vérifié et non exécuté quand aucune imprimante n'est configurée.
- Le guide existe pour l'instant en allemand et en anglais ; hongrois, espagnol et français affichent l'anglaise comme avant.

## 1.14.1
### Ligne de commande : impression
- **Étape `print` dans les enchaînements :** imprimante, papier, bac, support, recto verso (`none` | `long` | `short`), couleur (`color` | `gray`), copies, tri et plage de pages – plus toutes les options de la boîte d'impression (step & repeat, brochure, poster etc.), le profil colorimétrique de l'imprimante issu des réglages admin et les options brutes du pilote directement. `dry_run` n'envoie rien et montre seulement ce qui serait envoyé.
- L'impression passe par le même chemin que la boîte d'impression : avec sélection automatique du bac et les réglages constructeur sous Windows.
- Les valeurs sont acceptées comme valeur du pilote, comme nom affiché ou comme fragment non ambigu ; si quelque chose ne correspond pas, le message d'erreur énumère toutes les valeurs possibles.
- Le PDF reste inchangé après l'impression – continuer, enregistrer ou réimprimer avec d'autres réglages. Sans `output`, il ne fait qu'imprimer.
- **Nouvelles commandes :** `printers` (imprimantes avec état et imprimante par défaut) et `caps <imprimante>` (toutes les options du pilote avec leurs choix, les formats de papier et l'option responsable du papier, bac, support, recto verso, couleur, bac de sortie et les finisseurs – agrafage, perforation, pliage, dos carré cousu, coupe, décalage).
- En interne : la session d'impression vit désormais sans Qt dans `pdfdruck/session.py` pour que la CLI puisse l'utiliser ; le programme la reçoit via `gui/common.py` comme avant.
- Paquet de tests : les enchaînements 30 et 31 sont des essais à blanc (`dry_run`) et participent à « tout tester » ; dans le dossier séparé `ablaeufe-echt-drucken/` se trouvent deux enchaînements qui impriment vraiment (non exécutés automatiquement).

## 1.14.0
### Ligne de commande : enchaînements
- **Plusieurs travaux à la suite dans un fichier JSON versionné** (« enchaînement », version de format 1) : les étapes s'exécutent l'une après l'autre, chacune travaille avec le résultat de la précédente. La sortie n'est écrite que si tout a réussi.
- **Nouvelles commandes :** `run` (exécuter un enchaînement, aussi avec plusieurs entrées – les images et fichiers Office sont convertis au préalable et fusionnés avec les PDF), `check` (valider sans exécuter, toutes les erreurs en une fois), `schema` (schéma JSON du fichier d'enchaînement ou d'un travail), `inspect` (informations du document : pages, formats, format final/fond perdu, constats du prévol – avec `--check`), `version --json` (version, version d'API et de format, travaux disponibles).
- **Variables** dans le chemin de sortie : `${…}` depuis `--var` ; intégrées `${input}`, `${dir}`, `${stem}`, `${date}` et `${workflow_dir}`.
- **Les fautes de frappe sont des erreurs :** les réglages inconnus et les types incorrects sont signalés, rien ne retombe silencieusement sur une valeur par défaut.
- **Pour les programmes externes :** événements JSON stables (`start` → `step` → `progress` → `step_done` → `done`) et codes d'erreur fixes (`usage`, `not_found`, `invalid`, `failed`, `cancelled`) avec étape et travail ; la version d'API et de format est dans `version --json`. L'interface est documentée dans [docs/cli-api.md](docs/cli-api.md) (anglais, avec résumé en allemand) – le contrat contraignant pour les programmes externes, lié depuis tous les README.

## 1.13.2
### Boîte d'impression : aperçu en arrière-plan
- **Aperçu sans attente :** la feuille est montée et dessinée dans le processus de rendu désormais – la fenêtre n'attend plus. Avec un gros fichier, l'aperçu prend 0,001 s dans la fenêtre principale au lieu de blocages allant jusqu'à 6 s auparavant. Si quelque chose change pendant qu'un calcul est encore en cours, seul l'état le plus récent est dessiné jusqu'au bout.
- L'attente reste : l'aperçu n'est fini qu'après 2–5 s, car le dessin de la page elle-même prend ce temps. Mais la fenêtre reste utilisable pendant ce temps.
- **Copies multiples (p. ex. step & repeat) :** la page n'est rendue qu'une fois au lieu d'une fois par copie – environ deux fois plus vite. L'image s'écarte minimalement car c'est une image tramée ; seule une trame très fine laisse voir un léger moiré. L'impression continue à partir de l'original.
- **Sans copies multiples,** l'aperçu est identique au pixel près à avant (comparé pour pages simples, 9 sur 1, brochure, plieurs et duplex).
- **Format final/fond perdu** vient maintenant des données de page sans charger les pages – les valeurs sont les mêmes qu'avant.
- **Aperçu des plieurs** est également calculé en arrière-plan.
- **Toujours dans la fenêtre principale :** passer à « Brochure en plieurs » prend encore environ 0,9 s ; la génération des plieurs n'a pas été externalisée.
- **Vue de page :** les grandes images de page sont mises à l'échelle grossièrement immédiatement au zoom ; l'image propre arrive en arrière-plan. La limite supérieure de l'image de page reste inchangée à 16 mégapixels.

### Fusionner sous Windows
- **Une seule fenêtre :** si plusieurs fichiers arrivent en même temps, ils atterrissent tous dans la même fenêtre. Testé avec 12 appels lancés simultanément : 1 fenêtre, 12 fichiers, triés par nom.
- **Nouveaux boutons :** « Ajouter un dossier … », monter/descendre et « Trier par nom ». Les fichiers peuvent aussi être glissés dedans ; la fenêtre affiche combien elle en contient.
- **Pour de nombreux plans :** le mieux est « Envoyer vers → Passermark – fusionner » – il transmet tous les fichiers d'un coup et est créé une seule fois au premier démarrage. Sinon, ajouter directement le dossier entier dans la fenêtre.
- **Barre latérale :** les pages sélectionnées peuvent être déplacées. La barre jaune montre où elles atterriront ; au bord, la barre défile automatiquement.

## 1.13.1
### Correctif de vitesse
- Légères améliorations de vitesse dans la nouvelle vue (rendu).

## 1.13.0
### Vue plus rapide (refonte du rendu)
- **Rendu dans un processus séparé :** les pages sont rendues par un processus en arrière-plan (`passermark-cli render-server`) ; l'interface n'attend plus jamais. Une seule demande est en vol à la fois – en feuilletant vite, les demandes périmées ne s'accumulent plus. Si le processus plante, il redémarre ; s'il ne démarre pas (ou si le PDF est protégé par mot de passe), la vue rend dans le programme comme avant.
- **Une image par page :** chaque page est rendue une fois à peu près au double de la taille d'affichage ; les niveaux de zoom en deçà et les vignettes en sont seulement mis à l'échelle. Les images d'une page sont décompressées une seule fois, au lieu d'une fois par niveau de zoom et par vignette.
- **Le zoom fort ne rend que la partie visible,** au pixel près même en vue pivotée. À 400 % la page est brièvement floue puis nette (auparavant agrandie et floue).
- **Enregistrer sur le même fichier fonctionne maintenant sous Windows :** le fichier est lu en mémoire et reste libre sur le disque.
- **Mode édition :** pendant le déplacement, l'objet suit en semi-transparent ; après application, les anciennes images restent comme espaces réservés et sont renouvelées en arrière-plan, la page éditée d'abord. Avant, tout devenait blanc et toutes les vignettes étaient rendues à nouveau dans la fenêtre principale.
- **Le contrôle automatique lit directement les fichiers non modifiés** – à l'ouverture, le réenregistrement dans la fenêtre principale disparaît.
- Dépannage : avec `PASSERMARK_RENDER=local`, tout fonctionne comme avant – un moyen rapide de savoir si la cause est le nouveau processus de rendu.
- Limite connue : relâcher un objet en mode édition prend encore environ 1 s sur les pages lourdes (le contrôle de sécurité compare la page avant et après). Un élément utilisé sur plusieurs pages peut changer partout par une modification ; c'est pourquoi après l'édition toutes les pages sont rendues à nouveau en arrière-plan, celle éditée en premier.

## 1.12.6
### Ajustements du prévol
- Petits ajustements de « Réduire la taille du fichier » (`shrink`) et des contrôles du prévol ; traductions complétées ; manuel de la CLI (DE/EN) mis à jour.

## 1.12.5
### Licences
- L'installateur et l'AppImage incluent désormais tous les avis de licence des tiers (paquets Python, Qt LGPL-3.0, Ghostscript AGPL-3.0 avec référence au code source, bibliothèques système embarquées), consultables via la nouvelle entrée de menu Aide → Licences.
- README : nouvelle section sur les licences des tiers, code source disponible sur demande.
### Documentation
- Le manuel de la CLI (DE/EN) est mis à jour avec `shrink` et `flatten_softmask`.

## 1.12.4
### Réduire la taille du fichier (nouveau)
- Accessible depuis l'onglet « Taille du fichier » ou Document → « Réduire la taille du fichier … », y compris pour les fichiers non signalés comme trop volumineux.
- Chaque mesure s'active et se désactive individuellement :
  - **Sans perte, activé par défaut :** réécrire (supprime les anciennes versions), supprimer les ressources inutilisées, fusionner les doublons (polices, images, profils ICC), retirer les données d'édition et les vignettes, recompresser les images sans perte (retire aussi le ZIP autour du JPEG si plus petit).
  - **Désactivé par défaut :** 16 → 8 bits, supprimer les pièces jointes, supprimer le contenu des calques masqués.
  - **Sous-échantillonnage optionnel :** à 300/240/150/100 dpi avec seuil et qualité JPEG, mesuré au plus grand placement. Les masques doux sont mis à l'échelle en même temps.
- Le résultat s'ouvre dans une nouvelle fenêtre et l'original reste inchangé. Si le résultat n'est pas plus petit, le fichier est conservé tel quel.
- CLI : `passermark-cli shrink in.pdf out.pdf [--set downsample=true --set target_dpi=150 …]`
- Exemple : un fichier de 34 Mo avec le même profil CMJN intégré 90 fois est descendu à 0,5 Mo, identique au pixel près.

## 1.12.3
### Prévol (preflight)
- **Nouvel onglet « Taille du fichier » :** montre où vont les octets : images, polices, profils colorimétriques, données d'édition Illustrator/Photoshop, vignettes, pièces jointes, contenu des pages.
  - Liste aussi les anciennes versions enregistrées, les doublons et les plus grandes images avec leur résolution effective.
  - Avertit des fichiers très volumineux (plus de 20 Mo par surface A4) et des doublons volumineux.

## 1.12.2
### Prévol (preflight)
- **Dégradés transparents (masque doux dans les motifs) :** détectés et réparables. Certains RIP/traceurs les impriment sous forme d'une zone noire qui recouvre les images situées dessous. La nouvelle réparation « Convertir les dégradés transparents en images (300 dpi) » ne rend que les dégradés concernés, avec ce qui se trouve dessous, sous forme d'une image opaque. Le texte et les vecteurs au-dessus restent intacts. Ghostscript n'est pas nécessaire.
- **Photos HDR (gain map) :** une photo HDR de téléphone ouverte avec les deux images est maintenant détectée par le contrôle. Réparation : « Supprimer les pages auxiliaires HDR … », avec taille au choix et fusion optionnelle du gain map.
- **Nouvel onglet « Images et couleurs » :**
  - Espace colorimétrique par image et par page (RVB, CMJN, niveaux de gris, tons directs), y compris le nom exact du profil ICC et l'intention de rendu (output intent).
  - Résolution effective par placement, également pour les images utilisées plusieurs fois ou dans des formulaires.
  - Taille maximale recommandée à 300 et 150 dpi, plus l'échelle maximale par page.
  - Avertissements pour basse résolution et informations sur le contenu RVB et les tons directs.

## 1.12.1
- **Édition : plusieurs objets et lignes à la fois.** « Agrandir / déplacer … », « Supprimer
  l'objet », « Appliquer » (police et taille) et « Supprimer la ligne » s'appliquent désormais à
  tous les objets ou lignes choisis, plus seulement à un seul. Avec plusieurs lignes sélectionnées,
  le champ texte est verrouillé – modifier le texte ne fonctionne qu'avec une seule ligne
- **Édition : changer la couleur.** Nouveau bouton « Couleur … » pour les lignes de texte et les
  objets vectoriels, au choix CMJN (par défaut, pour l'impression) ou RVB ; pour les vecteurs,
  remplissage et contour se règlent séparément. Le noir 0/0/0/100 reste du noir pur. La couleur est
  posée directement dans le contenu de la page – tout ce qui est hors de la sélection reste
  inchangé, y compris les objets qui n'ont fait qu'hériter leur couleur
- **Édition : vue d'ensemble.** Les onglets affichent le nombre (« Texte (12) », « Objets (40) ») ;
  dans l'onglet « Objets » un filtre par vecteurs ou images est disponible, avec le nombre par type.
  Avec un filtre actif, un clic sur la page ne sélectionne que ce type
- **Photos HDR de téléphone (iPhone, Android) reconnues.** Ces JPG contiennent à côté de la photo
  une carte de luminance grise pour les écrans HDR. Auparavant, cela devenait une deuxième page
  d'une autre taille – aux couleurs fausses au traceur. Désormais un avis s'affiche à l'ouverture ;
  « Réparer » donne une page avec la photo inchangée, taille au choix (comme l'image auxiliaire ou
  comme enregistrée dans la photo). La carte de luminance peut être intégrée en option. Sans
  demande (ligne de commande, impression directe), la réparation est automatique
- **Corrigé : taille de police du texte sur tracé.** Après modification, la liste continuait
  d'afficher l'ancienne taille et chaque nouvelle modification agrandissait encore (24 → 36 →
  54 pt). La taille réelle s'affiche maintenant ; les arcs courts avec peu de lettres sont
  également reconnus comme texte sur tracé. « Appliquer » sans modification laisse la page
  intacte
- **Corrigé : ordre Z.** « Un pas devant » sur l'objet le plus haut signalait à tort « structure de
  la page non reconnue » – maintenant tout reste simplement tel quel
- **Corrigé : faire glisser du texte avec la souris** s'interrompait avec un message d'erreur sur
  certains PDF (p. ex. de Chrome)
- Traductions ajoutées pour la disposition des poses dans le dialogue d'impression (anglais,
  hongrois, espagnol, français)

## 1.11.3
- **Boîte de dialogue VDP relookée.** Les données variables affichent le même visage que le
  dialogue d'impression : quatre sections numérotées repliables (champs, données, numérotation,
  sortie) et, en haut, une « Guide » repliée. Les explications des champs deviennent des
  info-bulles et n'apparaissent sous le champ que via le nouveau commutateur « Afficher les
  textes d'aide ». L'ancienne note de sortie renvoie désormais à l'ordre du dialogue
  d'impression (Poses, « Page suivante sur chaque pose »). Le widget CollapsibleSection vit
  dans common.py, partagé par les deux dialogues.
- **Boîte de dialogue d'impression sans onglets.** Le sélecteur de mode en haut (« Que faut-il
  imprimer ? ») guide désormais dans une seule colonne continue : préréglage, mode, panneau du
  mode, mise à l'échelle (« Comment sur la feuille ? »), traits de coupe, papier/sortie, finisseur,
  gestion des couleurs. L'ancienne navigation par onglets disparaît.
- **Le pas répété (Step & Repeat) devient un mode à part.** « Nutzen » rejoint le sélecteur de mode
  à côté des pages simples, plusieurs par feuille, livret et affiche – avec un texte explicatif
  comme les autres modes. L'ancienne case à cocher est remplacée par le bouton de mode ; le panneau
  Nutzen apparaît au même endroit que les autres panneaux de mode.
- **« Comment sur la feuille ? »** mise à l'échelle et orientation forment un seul groupe :
  ajuster/taille d'origine/réduire/personnalisé, rotation, rotation automatique, centrage, marges.
  Le choix d'échelle (ajuster/taille réelle/…) est visible et effectif dans tous les modes : ajuster = valeur par défaut du mode, taille réelle/réduire/personnalisé
  remplace la mise à l'échelle du mode – les champs du mode (échelle par tuile, échelle Nutzen, affiche) restent en place.
- **Miroir et options du pilote repliables.** Les deux sections restent bien visibles avec un
  titre clair et ne se déplient qu'au besoin – toutes les options inchangées.
- **Reliure livret : « Standard » en premier.** La piqûre à cheval classique (« toutes les feuilles
  imbriquées, pliées une fois ») ouvre désormais la liste des types sous le nom clair « Standard » –
  le compteur « feuilles par cahier » n'apparaît que pour les cahiers groupés et ne peut plus
  suggérer un réglage sans effet.
- **Sections repliables uniformes.** Chaque bloc de la nouvelle colonne – préréglage, sélecteur de
  mode (« Que faut-il imprimer ? »), « Comment sur la feuille ? », traits de coupe, papier/sortie,
  finisseur, gestion des couleurs, miroir, pilote – porte le même en-tête repliable, à taille
  identique. Les boutons de mode sont empilés verticalement : toutes les étiquettes restent
  lisibles ; le panneau du mode se réduit au mode visible (plus d'espace vide). On peut toujours
  quitter le mode « Nutzen ».
- **Traductions :** 26 messages nouveaux/complétés par langue (EN/DE/ES/FR/HU) ; les chaînes
  1.11.1 manquantes dans les catalogues ES/FR/HU/EN ont été complétées. Les anciens préréglages
  restent entièrement compatibles (handling size/multiple/sr se chargent toujours).

## 1.11.2
- **Étape 2 : monter la feuille à nouveau.** La feuille terminée de l'étape 1 est montée une seconde fois
  sur un format cible librement choisi (formats de l'appareil ou dimensions personnalisées en mm) –
  ligne par ligne, toujours centrée, contenu inchangé ; le résultat peut être émis comme nouveau document
  via un bouton (nouvel onglet), l'aperçu le montre comme à l'étape 1 et le dialogue se ferme ensuite.
  La rotation et l'orientation de l'étape 1 s'appliquent aussi à l'étape 2. Grille : 0 × 0 = automatique
  (autant que possible).
- **Utiliser les traits de coupe existants.** Avec les documents dotés d'un format final (TrimBox), les
  côtés extérieurs du bloc de poses montrent le vrai bord du document – les traits de coupe existants
  restent visibles ; les traits propres restent activables par case à cocher comme avant.
- **Monter la grille exactement.** Une grille définie (p. ex. 3 × 3) reste toujours exacte à l'étape 1 et
  à l'étape 2 – si elle ne tient pas sur la feuille, elle est rognée symétriquement au bord avec un
  avertissement, jamais annulée.
- **Format cible planifié sans marges :** p. ex. deux feuilles A4 de l'étape 1 tiennent proprement sur un A3.
- Le chemin d'impression et l'orientation de l'étape 1 restent inchangés.

## 1.11.1
- **Formats personnalisés : uniquement « Enregistrer en PDF ».** Les formats créés soi-même ne sont plus
  envoyés aux imprimantes – les pilotes et spoolers Windows n'acceptent souvent pas les tailles personnalisées
  (feuilles blanches, abandons) ; avec « Enregistrer en PDF » (★), ils restent entièrement utilisables
- **Rognage : deux nouveaux modes.** « Rogner les bords » : rogner la page sur les quatre côtés en mm, sans
  format cible ; « Supprimer l'espace blanc » : détecte le contenu visible (bruit JPEG compris), le nouveau
  format de page résulte du cadre du contenu ± marge (négative possible), le contenu reste 1:1 (seulement déplacé)

## 1.11.0
- **Données variables – fenêtres (groupes de pages).** Pour les gabarits multi-pages, chaque champ appartient
  à une fenêtre (p. ex. « rectos (nom), versos (code QR) ») ; les fenêtres peuvent être créées, renommées et
  supprimées – leurs champs rejoignent alors la première fenêtre. Sélection des pages par fenêtre : toutes,
  impaires (rectos), paires (versos) ou plages (« 1,3-5 ou impaires 1-50 ») ; sans sélection propre, la couche
  de base « toutes les pages » s'applique. Répartition « feuille par feuille » (d'abord toutes les pages avec
  l'enregistrement 1) ou « page par page » (d'abord la page 1 avec tous les enregistrements) ; affichage
  « {0} enregistrements → {1} pages » et avertissement « – {0} pages sans fenêtre ! »
- **Aperçu VDP :** format final en vert, fond perdu en rouge ; cadre intérieur réglable (ligne guide)
- **Indicateur de page « actuelle / total »** dans la barre d'outils ; saisir un numéro et Entrée pour y aller
- **Règles, mesure et affichage du format final en permanence dans la barre d'outils principale** – dans
  tous les espaces de travail
- **Format final et fond perdu dans la vue principale :** bordure intérieure (format final) en vert au lieu
  de rouge, fond perdu en pointillé rouge discret au lieu d'une surface pleine
- **Mesure avec aimantation :** avec Ctrl maintenue, le réticule s'aimante aux lignes de coupe et intérieures
  (bord de page, format final, fond perdu) ainsi qu'aux bords d'images et aux lignes vectorielles – jamais
  au texte ; le réticule d'aperçu colle au bord tant que la souris ne s'en éloigne nettement ; Maj verrouille
  toujours horizontal/vertical/45°

## 1.10.7
- **CutContour : formes de base sans calcul.** Nouveau placement « Sur le format final (sans calcul) » :
  rectangle, rectangle arrondi, cercle … sont posés directement sur le format final (TrimBox, sinon la page) –
  pas de rendu, pas de détection du motif, pas de processus de travail, en une fraction de seconde. Distance,
  taille, décalage et glissement à la souris fonctionnent comme avant. Le calcul n'a lieu qu'avec « Contour »
  ou lorsque la forme est placée autour du motif ou par objet. Ligne de commande : `--set fit=trim`
- **Valeur par défaut dans CutContour :** rectangle sur le format final (tant qu'aucun dernier réglage
  personnel n'est enregistré)

## 1.10.6
- **Correctif Windows : CutContour restait bloqué à 0 %** (depuis 1.10.5). Le passage de la sortie en ligne
  de commande en UTF-8 est de nouveau supprimé ; le correctif pour « Diviser les pages » reste (messages de
  progression en ASCII pur)
- CutContour : plus d'erreur si un calcul d'aperçu arrive après la fermeture de la fenêtre
  (« expected LP_struct_fpdf_document_t … NoneType »)

## 1.10.5
- **Correctif Windows :** « Diviser les pages » (et toute tâche dont le message contient des caractères comme
  « → ») s'interrompait avec `UnicodeEncodeError … cp1252`. La ligne de commande bascule désormais elle-même
  sa sortie en UTF-8 ; les messages de progression vers l'interface sont en ASCII pur
- `SECURITY.md`, `CONTRIBUTING.md` et les modèles GitHub pour les rapports de bug et les suggestions inclus
  dans le paquet

## 1.10.4
- README bilingue : `README.md` (anglais) et `README.de.md` (allemand), à jour (diviser les pages, données
  variables, saisie des données, toutes les tâches en ligne de commande) et avec une note sur l'état du projet
- Exemple de configuration `data/defaults.example.json` avec des noms d'imprimantes neutres

## 1.10.3
- **Diviser les pages via le clic droit :** sélectionner des pages dans la barre latérale → clic droit →
  **Diviser** → « Couper en deux verticalement » / « Couper en deux horizontalement » – immédiatement, uniquement
  les pages sélectionnées, sans page de comparaison. « Grille / plus d'options … » ouvre le dialogue avec la
  sélection préréglée

## 1.10.2
- **Données variables – recto et verso :** nouveau « Pages par enregistrement » (sous 2.) : 2 = pages 1+2 →
  enregistrement 1, 3+4 → enregistrement 2 … – que le modèle ait 2 pages ou déjà toutes les cartes (p. ex.
  200 pages pour 100 cartes de visite). Les champs « Uniquement sur ces pages » connaissent désormais
  **impaire** et **pair**, combinables avec des plages (« impair 1-50 »). Exemple 7 : carte de visite avec le
  nom au recto et une carte QR au verso
- **Autres variables :** {{datum}}, {{zeit}}, {{jahr}}, {{monat}}, {{tag}}, {{wochentag}}, {{kw}},
  {{datum_iso}}, {{datum:FORMAT}}, {{seite}}, {{seiten}}, {{vorlagenseite}}, {{datensatz}},
  {{datensaetze}}, {{datei}}, {{zufall}}, {{zufall:N}}, {{code:N}}, {{uuid}}. Le bouton **?** à côté du
  contenu les affiche toutes avec une valeur d'exemple, un double-clic insère. Les colonnes CSV de même nom
  ont priorité
- Un double-clic sur une colonne **remplace** un {{nr}} inchangé au lieu de le laisser devant
- **Diviser les pages** (Pages → Diviser les pages …, espace de travail Édition) : couper en deux
  verticalement/horizontalement ou en grille, toutes/actuelles/pages sélectionnées ou plage, uniquement les
  doubles pages, ordre de droite→gauche ; avec aperçu des traits de coupe. **Diviser les doubles pages** en un
  clic pour les brochures mal exportées. Sans perte (le contenu n'est ni copié ni tramé), les pages tournées
  telles qu'on les voit ; avec un format final la division se fait dedans et le fond perdu reste dehors.
  Ligne de commande : tâche `split`
- **Barre latérale :** les vignettes tournent avec « Pivoter la vue à gauche/droite »
- **Corrigé : l'ouverture depuis l'extérieur atterrissait dans une fenêtre verrouillée** (Windows, clic
  droit/double-clic pendant qu'un outil est ouvert dans une fenêtre) – désormais sa propre fenêtre. Cause :
  l'ouverture dans la fenêtre de démarrage vide laissait un onglet vide invisible ; la fenêtre vide est
  maintenant utilisée elle-même. Les résultats d'une fenêtre verrouillée s'ouvrent aussi dans leur propre
  fenêtre

## 1.10.1
- **Utiliser directement son propre CSV avec d'autres noms de colonnes :** Données variables → Ouvrir CSV
  reconnaît à quoi convient le tableau (« Le tableau convient à : QR – carte de visite »), **Créer le champ
  adapté** crée le code QR avec ce type. Les colonnes sont associées automatiquement – y compris les noms
  anglais, hongrois, espagnols, français et les en-têtes des exports de contacts d'**Outlook, Google et
  Thunderbird**. Le CSV reste inchangé
- **Associer les colonnes …** dans le champ QR avec un type : choisir la colonne par donnée, « laisser vide »
  ou automatique ; avec aperçu du contenu final. Sous le type s'affiche ce qui vient d'où et ce qui manque.
  L'association est enregistrée dans le préréglage (`qr_map`) et vaut aussi en ligne de commande
- Saisie des données : un CSV aux noms de colonnes étrangers ne reçoit plus de colonnes en double ; l'en-tête
  montre l'association (« First Name → Vorname »). `datencheck` reconnaît aussi les noms de colonnes
  étrangers
- Dossier d'exemples : `kontakte-outlook.csv` (voici à quoi ressemble un export Outlook) ; le guide
  complété avec « Son propre CSV avec d'autres noms de colonnes »

## 1.10.0
- **Saisir les données** (espace de travail Données variables, menu Manipulation de document, ou dans le
  dialogue Données variables sous 2.) : créer le tableau de données directement dans Passermark. Les colonnes
  adaptées par type – **carte de visite QR (vCard), accès Wi-Fi, e-mail, adresse web, appel, SMS,
  rendez-vous, lieu**, texte QR libre, **Code 128**, **EAN-13**, texte avec colonnes propres. Chaque ligne est
  vérifiée immédiatement (données obligatoires, chiffre de contrôle EAN, umlauts dans le Code 128, date …), à
  droite le code fini de la ligne choisie. Coller depuis Excel avec Ctrl+V, dupliquer des lignes, remplir une
  colonne avec une série de numéros (crée aussi les lignes), colonnes propres. Enregistrer en CSV (UTF-8 avec
  BOM, point-virgule – Excel lit correctement les umlauts)
- **« Utiliser dans les données variables »** reprend le tableau comme source de données et crée le champ
  adapté
- **Champ QR « Type de code QR » :** contenu tel que saisi ou composé à partir des colonnes du tableau (vCard,
  Wi-Fi, mailto, tel, SMS, rendez-vous, géo). Le CSV reste lisible ; Passermark construit le contenu du code
  lors de la génération
- **Zone de silence :** le code QR et le Code 128 ont désormais une bordure blanche dans le champ
  (désactivable). Sans elle, les codes proches d'un autre contenu étaient mal lisibles. *Préréglages
  existants : le code QR devient un peu plus petit dans le champ à cause de cela*
- **Un EAN-13 à 13 chiffres avec un mauvais chiffre de contrôle est désormais une erreur** (avec le bon numéro
  dans le message) – auparavant le dernier chiffre était remplacé en silence
- Ligne de commande : `datenarten`, `datenvorlage <type> [fichier.csv]`, `datencheck <fichier.csv> [type]`
  (code retour 1 en cas de problème) ; dans le préréglage `qr_type` par champ QR
- Exemples 5 (carte de visite depuis une liste de contacts) et 6 (accès Wi-Fi) ; le guide « Données variables »
  avec une nouvelle section « Saisir les données », guide CLI complété
- Les tests relisent désormais réellement les codes générés : QR et EAN-13 avec OpenCV (si installé), Code 128
  avec son propre lecteur avec somme de contrôle
- Corrigé : les données variables prenaient « une copie du document entier par enregistrement » sans choisir
  la distribution au lieu de « l'enregistrement suivant sur chaque page »







