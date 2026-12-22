# Pitch AquaMind AI — 3 à 5 minutes

**1. Le problème (30 s).** Au Maroc, anticiper un déficit de pluie et comparer des choix de partage de l'eau demande de réunir des données dispersées. AquaMind AI est un prototype d'aide à la décision sur le bassin du Tensift.

**2. Les données (40 s).** 44 ans de pluie quotidienne NASA sur un point près de Marrakech (16 071 jours, soit 528 mois) et quatre mois d'observations de cinq barrages. Je les garde séparés : leurs périodes ne se recouvrent pas.

**3. La méthode (60 s).** Je calcule le SPI-3, un indice de sécheresse météorologique, calibré sur 1981–2010. Je prévois sa valeur un mois plus tard avec une régression Ridge, entraînée sur 2011–2018, réglée sur 2019–2021 et évaluée une fois sur 2022–2024.

**4. Le résultat, honnêtement (60 s).** L'erreur moyenne est de 0,645 contre 0,965 pour la référence simple, soit 33 % de moins. Mais le modèle ne détecte que 2 mois secs sur 8 : ce n'est pas un système d'alerte, et l'application l'écrit à l'écran.

**5. Démonstration (60–90 s).** Vue d'ensemble, courbe de sécheresse et comparaison, barrages avec le jour manquant laissé vide, puis le scénario fictif : 100 000 m³ pour 125 000 m³ demandés. La pondération ne crée pas d'eau, elle déplace le manque de 25 000 m³ vers l'agriculture.

**6. Ingénierie et suite (30 s).** Une commande reconstruit tout hors réseau et les tests vérifient les résultats. La suite : plusieurs points de grille, images satellite, puis une API et un assistant qui cite ses sources.

## Questions probables

- **Pourquoi pas un réseau de neurones ?** 96 mois d'entraînement : un modèle plus complexe surapprendrait.
- **Peut-on prévoir les barrages ?** Pas avec quatre mois de données, sans apports ni prélèvements.
- **Qu'avez-vous appris de la reproductibilité ?** La reconstruction sur une installation vierge échouait à cause d'horodatages inclus dans des empreintes ; les valeurs, elles, étaient identiques.
