import csv
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import os

def create_image_with_text(background_image_path: str, category: str, reference: str, output_path: str):
    """
    Crée une image de 360x360 en ajoutant du texte sur une image de fond.
    """
    try:
        # Ouvrir l'image de fond depuis le chemin et la convertir en mode RGBA
        background = Image.open(background_image_path).convert("RGBA")

        # Redimensionner l'image à 260x260
        background = background.resize((360, 360), Image.LANCZOS)
        
        # Ajouter un shape noir semi-transparent
        overlay = Image.new("RGBA", background.size, (0, 0, 0, 243))
        background = Image.alpha_composite(background, overlay)
        
        # Convertir en niveaux de gris et appliquer le contraste
        background = background.convert("L")
        enhancer = ImageEnhance.Contrast(background)
        background = enhancer.enhance(3.0)
        
        # Convertir l'image en mode RGB pour dessiner le texte
        background = background.convert("RGB")
        draw = ImageDraw.Draw(background)
        width, height = background.size

        # --- AJOUT DU LOGO ---
        # Définir le chemin du logo
        logo_path = "logo/gigga-logo-blanc.png"  
        logo = Image.open(logo_path).convert("RGBA")
        
        # Définir la taille du logo (par exemple, 100x100 pixels)
        logo_size = (277, 100)
        logo = logo.resize(logo_size, Image.LANCZOS)
        
        # Calculer la position du logo pour le centrer
        logo_x = (width - logo_size[0]) // 2
        logo_y = (height - logo_size[1]) // 2
        
        # Superposer le logo sur l'image de fond
        # Le masque est utilisé pour conserver la transparence du logo
        background.paste(logo, (logo_x, logo_y), logo)

        # Définir la police
        try:
            font_path = "fonts/Roboto-SemiBold.ttf"
            category_font = ImageFont.truetype(font_path, 25)
            reference_font = ImageFont.truetype(font_path, 25)
            product_name_font = ImageFont.truetype(font_path, 20) # Police plus petite pour le nom du produit
        except IOError:
            print("Police non trouvée. Utilisation de la police par défaut.")
            category_font = ImageFont.load_default()
            reference_font = ImageFont.load_default()
            product_name_font = ImageFont.load_default()

        text_color = "white"

        # Ajouter la catégorie en haut
        # category_text_width, category_text_height = draw.textsize(category, font=category_font)
        # category_position = ((width - category_text_width) / 2, 10)
        # draw.text(category_position, category, font=category_font, fill=text_color)

        # # Ajouter la référence en bas
        # reference_text_width, reference_text_height = draw.textsize(reference, font=reference_font)
        # reference_position = ((width - reference_text_width) / 2, height - reference_text_height - 10)
        # draw.text(reference_position, reference, font=reference_font, fill=text_color)

        # Utiliser textbbox() pour obtenir les dimensions
        bbox_category = draw.textbbox((0, 0), category, font=category_font)
        category_text_width = bbox_category[2] - bbox_category[0]
        category_text_height = bbox_category[3] - bbox_category[1]
        
        category_position = ((width - category_text_width) / 2, 50)
        draw.text(category_position, category, font=category_font, fill=text_color)

        # --- MODIFICATION POUR LA RÉFÉRENCE ---
        # Utiliser textbbox() pour obtenir les dimensions
        bbox_reference = draw.textbbox((0, 0), reference, font=reference_font)
        reference_text_width = bbox_reference[2] - bbox_reference[0]
        reference_text_height = bbox_reference[3] - bbox_reference[1]
        
        reference_position = ((width - reference_text_width) / 2, height - reference_text_height - 70)
        draw.text(reference_position, reference, font=reference_font, fill=text_color)

        # --- AJOUT DU NOM DU PRODUIT ---
        # On tronque le nom à 20 caractères
        product_name_truncated = (product_name[:20] + '...') if len(product_name) > 20 else product_name
        
        # Calculer la position juste en dessous de la référence
        bbox_product_name = draw.textbbox((0, 0), product_name_truncated, font=product_name_font)
        product_name_text_width = bbox_product_name[2] - bbox_product_name[0]
        # La position Y est la même que la référence, plus une petite marge
        product_name_position = ((width - product_name_text_width) / 2, height - 10 - reference_text_height - 25 )
        draw.text(product_name_position, product_name_truncated, font=product_name_font, fill=text_color)
        
        
        # Sauvegarder l'image
        background.save(output_path, format='WEBP')
        print(f"Image générée avec succès : {output_path}")

    except Exception as e:
        print(f"Une erreur est survenue lors de la création de l'image pour {category} - {reference} : {e}")
        return False
    return True

if __name__ == "__main__":
    csv_path = "input/catalogue-test.csv"
    output_dir = "output/"

    # Créer le dossier de sortie s'il n'existe pas
    os.makedirs(output_dir, exist_ok=True)

    updated_data = []
    
    try:
        with open(csv_path, mode='r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)

             # Récupérer les noms de colonnes existants et ajouter 'image'
            fieldnames = reader.fieldnames
            if 'Images' not in fieldnames:
                fieldnames.append('Images')

            for row in reader:
                # Récupérer les données de chaque ligne
                brand = row['Brands'] if row['Brands'] != '' else row['Catégories']
                reference = row['UGS'] if row['UGS'] != '' else row['References']
                product_name = row['Nom']  
                background_image_name = row['background_image'] if row['background_image'] != '' else 'placeholder.png' # On récupère le nom du fichier

                # Construire le chemin complet de l'image de fond
                background_image_path = os.path.join("input", background_image_name)

                # Nom du fichier de sortie
                output_filename = f"{(brand.lower() + '_' + reference.lower()).replace(' ', '_')}.webp" 
                output_path = os.path.join(output_dir, output_filename)

                # Appeler la fonction pour générer l'image
                success = create_image_with_text(background_image_path, brand, reference, output_path)
                # Si la création d'image a réussi, ajouter le nom de l'image au dictionnaire de la ligne
                if success:
                    row['Images'] = 'http://127.0.0.1:8080/giggamachinery/wp-content/uploads/2025/09/' + output_filename
                else:
                    row['Images'] = 'creation_failed'

                updated_data.append(row)

    except FileNotFoundError:
        print(f"Erreur : Le fichier CSV '{csv_path}' n'a pas été trouvé.")
        exit()
    except Exception as e:
        print(f"Une erreur inattendue est survenue : {e}")
        exit()

    # --- Écrire les données mises à jour dans le CSV ---
    if updated_data:
        # Écrire dans le même fichier, ou dans un nouveau fichier pour plus de sécurité
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(updated_data)
        print("\nLe fichier CSV a été mis à jour avec les noms des images générées.")
    else:
        print("Aucune donnée à écrire dans le fichier CSV.")