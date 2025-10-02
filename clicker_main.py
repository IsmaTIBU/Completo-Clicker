import pygame
import sys
from PIL import Image

# Initialiser pygame
pygame.init()

# Configuration de la fenêtre
LARGEUR = 800
HAUTEUR = 600
fenetre = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Completo Clicker")

# Couleurs
BLANC = (255, 255, 255)
NOIR = (0, 0, 0)
BLEU = (100, 150, 255)
VERT = (0, 255, 0)
OR = (255, 215, 0)

# Police pour le texte
police = pygame.font.Font(None, 74)
police_petite = pygame.font.Font(None, 36)
police_mini = pygame.font.Font(None, 24)

# Compteur de clics
clics = 0

# Animation du clic
echelle_clic = 1.0
animation_active = False
duree_animation = 100
temps_debut_animation = 0

# Charger l'image de fond
try:
    image_fond = pygame.image.load('images/casaEduardo.png')
    image_fond = pygame.transform.scale(image_fond, (LARGEUR, HAUTEUR))
    fond_charge = True
except:
    print("Image de fond 'casaEduardo.png' non trouvée")
    fond_charge = False

# Charger l'image du completo
try:
    image_completo_originale = pygame.image.load('images/completo.PNG')
    completo_charge = True
except:
    print("Image 'completo.PNG' non trouvée, utilisation d'un rectangle")
    completo_charge = False

# Position et taille de base de l'objet cliquable
completo_x_base = 200
completo_y_base = HAUTEUR // 2 - 50
completo_largeur_base = 400
completo_hauteur_base = 200

# Rectangle pour détecter les clics
completo_rect = pygame.Rect(completo_x_base, completo_y_base, completo_largeur_base, completo_hauteur_base)

# ============================================================
# CLASSE POUR GÉRER LES GIF ANIMÉS
# ============================================================

class ImageAnimee:
    def __init__(self, chemin, taille):
        self.frames = []
        self.frame_actuelle = 0
        self.temps_derniere_frame = 0
        self.delai_frame = 100
        self.est_gif = chemin.lower().endswith('.gif')
        
        if self.est_gif:
            try:
                gif = Image.open(chemin)
                frame_index = 0
                while True:
                    try:
                        gif.seek(frame_index)
                        frame_rgba = gif.convert('RGBA')
                        frame_str = frame_rgba.tobytes()
                        frame_surface = pygame.image.fromstring(frame_str, frame_rgba.size, 'RGBA')
                        frame_surface = pygame.transform.scale(frame_surface, taille)
                        self.frames.append(frame_surface)
                        frame_index += 1
                    except EOFError:
                        break
                
                try:
                    self.delai_frame = gif.info.get('duration', 100)
                except:
                    self.delai_frame = 100
                
                print(f"GIF chargé: {len(self.frames)} frames, délai: {self.delai_frame}ms")
            except Exception as e:
                print(f"Erreur chargement GIF {chemin}: {e}")
                surface = pygame.Surface(taille)
                surface.fill((255, 100, 200))
                self.frames.append(surface)
        else:
            try:
                img = pygame.image.load(chemin)
                img = pygame.transform.scale(img, taille)
                self.frames.append(img)
            except:
                surface = pygame.Surface(taille)
                surface.fill((255, 100, 200))
                self.frames.append(surface)
    
    def get_frame(self, temps_actuel):
        if len(self.frames) == 0:
            return None
        
        if len(self.frames) == 1:
            return self.frames[0]
        
        if temps_actuel - self.temps_derniere_frame > self.delai_frame:
            self.frame_actuelle = (self.frame_actuelle + 1) % len(self.frames)
            self.temps_derniere_frame = temps_actuel
        
        return self.frames[self.frame_actuelle]

# ============================================================
# SYSTÈME DE DÉBLOCAGE D'IMAGES
# ============================================================

images_debloquees = [
    {
        'seuil': 10,
        'nom': 'images/eduardo.png',
        'position': (-20, 300),
        'taille': (300, 300),
        'image': None,
        'debloquee': False,
        'texte': 'T\'AS DÉBLOQUÉ EDUARDO!'
    },
    {
        'seuil': 20,
        'nom': 'images/piero.png',
        'position': (550, 250),
        'taille': (194, 384),
        'image': None,
        'debloquee': False,
        'texte': 'Il faudrait aller se doucher là...!'
    },
    {
        'seuil': 30,
        'nom': 'images/piero_chef.png',
        'position': (550, 150),
        'taille': (194, 500),
        'image': None,
        'debloquee': False,
        'texte': 'C\'EST LE CHEF PATOTY!'
    },
    {
        'seuil': 40,
        'nom': 'images/soyese.gif',
        'position': (80, 150),
        'taille': (125, 222),
        'image': None,
        'debloquee': False,
        'texte': 'SOLAL QUI DENSE????'
    }
]

# Charger toutes les images (PNG et GIF)
for item in images_debloquees:
    item['image'] = ImageAnimee(item['nom'], item['taille'])

# Message de déblocage
message_deblocage = ""
temps_message = 0
duree_message = 3000

# Horloge pour contrôler les FPS
horloge = pygame.time.Clock()

# ============================================================
# BOUCLE PRINCIPALE
# ============================================================

en_cours = True
while en_cours:
    temps_actuel = pygame.time.get_ticks()
    
    for evenement in pygame.event.get():
        if evenement.type == pygame.QUIT:
            en_cours = False
        
        if evenement.type == pygame.MOUSEBUTTONDOWN:
            if evenement.button == 1:
                if completo_rect.collidepoint(evenement.pos):
                    clics += 1
                    print(f"Clic! Total: {clics}")
                    
                    animation_active = True
                    temps_debut_animation = temps_actuel
                    
                    for item in images_debloquees:
                        if clics == item['seuil'] and not item['debloquee']:
                            item['debloquee'] = True
                            message_deblocage = item['texte']
                            temps_message = temps_actuel
                            print(message_deblocage)
    
    if animation_active:
        temps_ecoule = temps_actuel - temps_debut_animation
        
        if temps_ecoule < duree_animation:
            progression = temps_ecoule / duree_animation
            echelle_clic = 1.0 + (0.05 * (1 - progression))
        else:
            echelle_clic = 1.0
            animation_active = False
    
    largeur_actuelle = int(completo_largeur_base * echelle_clic)
    hauteur_actuelle = int(completo_hauteur_base * echelle_clic)
    
    x_actuel = completo_x_base - (largeur_actuelle - completo_largeur_base) // 2
    y_actuel = completo_y_base - (hauteur_actuelle - completo_hauteur_base) // 2
    
    completo_rect = pygame.Rect(x_actuel, y_actuel, largeur_actuelle, hauteur_actuelle)
    
    # ============================================================
    # DESSINER TOUT
    # ============================================================
    
    if fond_charge:
        fenetre.blit(image_fond, (0, 0))
    else:
        fenetre.fill(BLANC)
    
    # Dessiner les images débloquées (avec animation pour GIF)
    for item in images_debloquees:
        if item['debloquee'] and item['image']:
            frame = item['image'].get_frame(temps_actuel)
            if frame:
                fenetre.blit(frame, item['position'])
    
    if completo_charge:
        image_completo_scaled = pygame.transform.scale(image_completo_originale, 
                                                       (largeur_actuelle, hauteur_actuelle))
        fenetre.blit(image_completo_scaled, (x_actuel, y_actuel))
    else:
        pygame.draw.rect(fenetre, (255, 140, 0), completo_rect)
        pygame.draw.rect(fenetre, NOIR, completo_rect, 3)
    
    texte_clics = police.render(f"Completos avalés: {clics}", True, BLANC)
    fond_texte = pygame.Surface((texte_clics.get_width() + 20, texte_clics.get_height() + 10))
    fond_texte.set_alpha(180)
    fond_texte.fill(NOIR)
    fenetre.blit(fond_texte, (LARGEUR // 2 - texte_clics.get_width() // 2 - 10, 40))
    fenetre.blit(texte_clics, (LARGEUR // 2 - texte_clics.get_width() // 2, 45))
    
    texte_instruction = police_petite.render("Clique sur le COMPLETO!!", True, BLANC)
    fond_instruction = pygame.Surface((texte_instruction.get_width() + 20, texte_instruction.get_height() + 10))
    fond_instruction.set_alpha(180)
    fond_instruction.fill(BLEU)
    fenetre.blit(fond_instruction, (LARGEUR // 2 - texte_instruction.get_width() // 2 - 10, HAUTEUR - 55))
    fenetre.blit(texte_instruction, (LARGEUR // 2 - texte_instruction.get_width() // 2, HAUTEUR - 50))
    
    y_offset = 100
    for item in images_debloquees:
        if not item['debloquee']:
            restant = item['seuil'] - clics
            if restant <= 50:
                texte = police_mini.render(f"Prochain: {restant} clics", True, OR)
                fond = pygame.Surface((texte.get_width() + 10, texte.get_height() + 5))
                fond.set_alpha(150)
                fond.fill(NOIR)
                fenetre.blit(fond, (10, y_offset))
                fenetre.blit(texte, (15, y_offset + 2))
                y_offset += 30
            break
    
    if temps_actuel - temps_message < duree_message and message_deblocage:
        texte_msg = police_petite.render(message_deblocage, True, OR)
        fond_msg = pygame.Surface((texte_msg.get_width() + 30, texte_msg.get_height() + 15))
        fond_msg.set_alpha(200)
        fond_msg.fill(NOIR)
        x_msg = LARGEUR // 2 - texte_msg.get_width() // 2 - 15
        y_msg = 120
        fenetre.blit(fond_msg, (x_msg, y_msg))
        fenetre.blit(texte_msg, (x_msg + 15, y_msg + 7))
    
    pygame.display.flip()
    horloge.tick(60)

pygame.quit()
sys.exit()