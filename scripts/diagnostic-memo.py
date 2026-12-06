# Diagnostic rapide de la recherche de Mémo, sans Albert : python3 scripts/diagnostic-memo.py
# Affiche pour chaque question le type de réponse (BILAN, CHEM, OK, VIDE) et les premières fiches retrouvées.
import sys; import pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import assistant_justes as a
Q=["Combien de trains sont partis de Drancy ?","Combien de convois vers Auschwitz ?","Parle-moi du convoi 73","C'est quoi le convoi 73 ?","Qu'est-ce que le train d'Angoulême ?","Les Tsiganes ont-ils été déportés ?","Le convoi Z","Y a-t-il eu des homosexuels déportés ?","Combien de déportés de France ?","Combien de déportés juifs ?","Qu'est-ce que Kaunas ?","Quels camps de mise à mort ?","Qu'est-ce qu'un centre de mise à mort ?","Combien de survivants du convoi 71 ?","Les enfants d'Izieu","Que s'est-il passé à Oradour-sur-Glane ?","Oradour","Tulle","La rafle du Vél d'Hiv","Combien d'enfants raflés au Vél d'Hiv ?","Quels villages martyrs ?","Montreuil-Bellay","camp de Saliers","Qui était Ange Alvarez ?","Marie Damiani","Le train fantôme","Combien de personnes dans le train fantôme ?","Où est passé le train fantôme ?","Justes à Avignon","Justes cheminots","Qu'est-ce qu'un Juste parmi les Nations ?","Le bleuet de France","Pourquoi le bleuet ?","Ravensbrück","Dachau","Le train de la mort","les tatoués","Nacht und Nebel","déportés NN","Combien de trains sur la carte ?","convoi n° 1","premier convoi de Juifs","dernier convoi","Train fantôme évasion","Luis Ortiz de la Torre","Marseille rafle janvier 1943","Mémo comment ça marche ?","Qu'y a-t-il sur ce site ?","camp des Milles","Rivesaltes"]
for q in Q:
  b=a.repere_direct(q) or a.convois_enfants_vel_dhiv(q) or a.bilan_depart_convois(q) or a.bilan_rafles(q) or a.bilan_catalogue(q)
  if b: print('BILAN |',q,'|',b[0][0][:90]); continue
  c=a.cheminots_reconnus(q)
  if c is not None: print('CHEM  |',q,'|',len(c)); continue
  r=a.rechercher(q)
  print(('VIDE  ' if not r else 'OK    ')+'|',q,'|',' ; '.join(x['label'][:35]+' ('+x['rubrique'][:12]+')' for x in r[:4]))

# Enfants (onglet enfants.html), ajoutés le 6 décembre 2026
for q in ["Sami Adelsheimer","Samy Adelsheimer","Charles Wodka","enfants déportés du 18e","école rue Ferdinand-Flocon","stèle du square Léon-Serpollet","Combien d'enfants de l'école de la rue Keller ?","enfants de la Folie-Titon"]:
  r=a.rechercher(q)
  print(('VIDE  ' if not r else 'OK    ')+'|',q,'|',' ; '.join(x['label'][:35]+' ('+x['rubrique'][:12]+')' for x in r[:4]))
