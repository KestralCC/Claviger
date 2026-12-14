"""Traduzioni. Ogni chiave ha 6 testi, nell'ordine di LANGS: it, en, es, fr, de, pt."""
LANGS = {"it": "Italiano", "en": "English", "es": "Español",
         "fr": "Français", "de": "Deutsch", "pt": "Português"}
_ORDER = list(LANGS)
_lang = "en"

def set_language(code):
    global _lang
    _lang = code if code in LANGS else "en"

def current():
    return _lang

def tr(key, **kw):
    row = T.get(key)
    text = row[_ORDER.index(_lang)] if row else key
    return text.format(**kw) if kw else text

T = {
 # primo avvio
 "setup_step": ("Passo {n} di 3", "Step {n} of 3", "Paso {n} de 3", "Étape {n} sur 3", "Schritt {n} von 3", "Passo {n} de 3"),
 "welcome": ("Benvenuto in Claviger", "Welcome to Claviger", "Te damos la bienvenida a Claviger", "Bienvenue dans Claviger", "Willkommen bei Claviger", "Bem-vindo ao Claviger"),
 "choose_lang": ("Scegli la lingua. Puoi cambiarla in seguito dalle impostazioni.", "Choose your language. You can change it later in settings.", "Elige el idioma. Podrás cambiarlo más tarde en los ajustes.", "Choisissez la langue. Vous pourrez la changer plus tard dans les paramètres.", "Wähle die Sprache. Du kannst sie später in den Einstellungen ändern.", "Escolha o idioma. Você pode alterá-lo depois nas configurações."),
 "lang_detected": ("Lingua del sistema rilevata: {lang}.", "System language detected: {lang}.", "Idioma del sistema detectado: {lang}.", "Langue du système détectée : {lang}.", "Erkannte Systemsprache: {lang}.", "Idioma do sistema detectado: {lang}."),
 "continue": ("Continua", "Continue", "Continuar", "Continuer", "Weiter", "Continuar"),
 "back": ("Indietro", "Back", "Atrás", "Retour", "Zurück", "Voltar"),
 "create_master": ("Crea la master password", "Create your master password", "Crea tu contraseña maestra", "Créez votre mot de passe principal", "Master-Passwort erstellen", "Crie sua senha mestra"),
 "master_label": ("Master password (almeno 12 caratteri)", "Master password (at least 12 characters)", "Contraseña maestra (mínimo 12 caracteres)", "Mot de passe principal (12 caractères minimum)", "Master-Passwort (mindestens 12 Zeichen)", "Senha mestra (mínimo de 12 caracteres)"),
 "repeat_pw": ("Ripeti la password", "Repeat the password", "Repite la contraseña", "Répétez le mot de passe", "Passwort wiederholen", "Repita a senha"),
 "no_recovery": ("Se la perdi, non si può recuperare: nessuno potrà aiutarti.", "If you lose it, it cannot be recovered: nobody will be able to help you.", "Si la pierdes, no se puede recuperar: nadie podrá ayudarte.", "Si vous la perdez, elle est irrécupérable : personne ne pourra vous aider.", "Geht es verloren, lässt es sich nicht wiederherstellen: Niemand kann dir helfen.", "Se você a perder, não será possível recuperá-la: ninguém poderá ajudar."),
 "create_vault": ("Crea vault", "Create vault", "Crear caja fuerte", "Créer le coffre", "Tresor erstellen", "Criar cofre"),
 "prefs_title": ("Preferenze di sicurezza", "Security preferences", "Preferencias de seguridad", "Préférences de sécurité", "Sicherheitseinstellungen", "Preferências de segurança"),
 "autolock": ("Blocco automatico dopo", "Lock automatically after", "Bloqueo automático tras", "Verrouillage automatique après", "Automatisch sperren nach", "Bloquear automaticamente após"),
 "clip_clear": ("Svuota gli appunti dopo", "Clear the clipboard after", "Vaciar el portapapeles tras", "Vider le presse-papiers après", "Zwischenablage leeren nach", "Limpar a área de transferência após"),
 "change_later": ("Potrai cambiare tutto dalle impostazioni.", "You can change everything later in settings.", "Podrás cambiarlo todo en los ajustes.", "Vous pourrez tout modifier dans les paramètres.", "Alles lässt sich später in den Einstellungen ändern.", "Você poderá alterar tudo nas configurações."),
 "start_using": ("Inizia a usare Claviger", "Start using Claviger", "Empezar a usar Claviger", "Commencer à utiliser Claviger", "Claviger verwenden", "Começar a usar o Claviger"),
 "restore_backup": ("Ripristina backup", "Restore backup", "Restaurar copia", "Restaurer une sauvegarde", "Backup wiederherstellen", "Restaurar backup"),
 # sblocco e robustezza
 "enter_master": ("Inserisci la master password", "Enter your master password", "Introduce tu contraseña maestra", "Saisissez votre mot de passe principal", "Master-Passwort eingeben", "Digite sua senha mestra"),
 "unlock": ("Sblocca", "Unlock", "Desbloquear", "Déverrouiller", "Entsperren", "Desbloquear"),
 "s_weak": ("Debole", "Weak", "Débil", "Faible", "Schwach", "Fraca"),
 "s_fair": ("Discreta", "Fair", "Aceptable", "Moyenne", "Mittel", "Razoável"),
 "s_good": ("Buona", "Good", "Buena", "Bonne", "Gut", "Boa"),
 "s_strong": ("Robusta", "Strong", "Robusta", "Robuste", "Stark", "Forte"),
 # schermata principale
 "all_items": ("Tutte le voci", "All items", "Todos los elementos", "Tous les éléments", "Alle Einträge", "Todos os itens"),
 "favorites": ("Preferiti", "Favorites", "Favoritos", "Favoris", "Favoriten", "Favoritos"),
 "sec_check": ("Controllo sicurezza", "Security check", "Revisión de seguridad", "Contrôle de sécurité", "Sicherheitsprüfung", "Verificação de segurança"),
 "categories": ("Categorie", "Categories", "Categorías", "Catégories", "Kategorien", "Categorias"),
 "new_category": ("Nuova categoria", "New category", "Nueva categoría", "Nouvelle catégorie", "Neue Kategorie", "Nova categoria"),
 "cat_name": ("Nome della categoria", "Category name", "Nombre de la categoría", "Nom de la catégorie", "Name der Kategorie", "Nome da categoria"),
 "settings": ("Impostazioni", "Settings", "Ajustes", "Paramètres", "Einstellungen", "Configurações"),
 "backup": ("Backup", "Backup", "Copia de seguridad", "Sauvegarde", "Backup", "Backup"),
 "lock_now": ("Blocca ora", "Lock now", "Bloquear ahora", "Verrouiller", "Jetzt sperren", "Bloquear agora"),
 "search_ph": ("Cerca nome, utente, sito…", "Search name, user, site…", "Buscar nombre, usuario, sitio…", "Rechercher nom, identifiant, site…", "Name, Benutzer, Website suchen…", "Buscar nome, usuário, site…"),
 "new_btn": ("+ Nuova", "+ New", "+ Nuevo", "+ Nouveau", "+ Neu", "+ Novo"),
 "clip_cd": ("Appunti svuotati tra {s} s", "Clipboard clears in {s} s", "El portapapeles se vacía en {s} s", "Presse-papiers vidé dans {s} s", "Zwischenablage wird in {s} s geleert", "Área de transferência limpa em {s} s"),
 "empty_detail": ("Seleziona una voce o creane una nuova.", "Select an item or create a new one.", "Selecciona un elemento o crea uno nuevo.", "Sélectionnez un élément ou créez-en un.", "Wähle einen Eintrag oder erstelle einen neuen.", "Selecione um item ou crie um novo."),
 "no_results": ("Nessuna voce trovata.", "No items found.", "No se encontró ningún elemento.", "Aucun élément trouvé.", "Keine Einträge gefunden.", "Nenhum item encontrado."),
 "edit": ("Modifica", "Edit", "Editar", "Modifier", "Bearbeiten", "Editar"),
 "delete": ("Elimina", "Delete", "Eliminar", "Supprimer", "Löschen", "Excluir"),
 "copy": ("Copia", "Copy", "Copiar", "Copier", "Kopieren", "Copiar"),
 "show": ("Mostra", "Show", "Mostrar", "Afficher", "Anzeigen", "Mostrar"),
 "hide": ("Nascondi", "Hide", "Ocultar", "Masquer", "Verbergen", "Ocultar"),
 "copy_pw": ("Copia password", "Copy password", "Copiar contraseña", "Copier le mot de passe", "Passwort kopieren", "Copiar senha"),
 "open": ("Apri", "Open", "Abrir", "Ouvrir", "Öffnen", "Abrir"),
 "f_name": ("Nome", "Name", "Nombre", "Nom", "Name", "Nome"),
 "f_user": ("Utente", "User", "Usuario", "Identifiant", "Benutzer", "Usuário"),
 "f_password": ("Password", "Password", "Contraseña", "Mot de passe", "Passwort", "Senha"),
 "f_site": ("Sito", "Website", "Sitio web", "Site web", "Website", "Site"),
 "f_category": ("Categoria", "Category", "Categoría", "Catégorie", "Kategorie", "Categoria"),
 "f_notes": ("Note", "Notes", "Notas", "Notes", "Notizen", "Notas"),
 "autotype": ("Scrivi password nella finestra attiva", "Type password into the active window", "Escribir la contraseña en la ventana activa", "Saisir le mot de passe dans la fenêtre active", "Passwort in das aktive Fenster tippen", "Digitar a senha na janela ativa"),
 "to_check": ("Da controllare: {issues}", "To review: {issues}", "Revisar: {issues}", "À vérifier : {issues}", "Zu prüfen: {issues}", "Revisar: {issues}"),
 "i_short": ("password corta", "short password", "contraseña corta", "mot de passe court", "kurzes Passwort", "senha curta"),
 "i_reused": ("password riutilizzata", "reused password", "contraseña reutilizada", "mot de passe réutilisé", "Passwort mehrfach verwendet", "senha reutilizada"),
 "i_old": ("non cambiata da un anno", "not changed in a year", "sin cambiar desde hace un año", "inchangé depuis un an", "seit einem Jahr nicht geändert", "sem alteração há um ano"),
 "delete_q": ("Eliminare {name}?", "Delete {name}?", "¿Eliminar {name}?", "Supprimer {name} ?", "{name} löschen?", "Excluir {name}?"),
 # finestre di dialogo
 "entry_title": ("Credenziale", "Credential", "Credencial", "Identifiant", "Zugangsdaten", "Credencial"),
 "favorite": ("Preferito", "Favorite", "Favorito", "Favori", "Favorit", "Favorito"),
 "generate": ("Genera password", "Generate password", "Generar contraseña", "Générer un mot de passe", "Passwort erzeugen", "Gerar senha"),
 "save": ("Salva", "Save", "Guardar", "Enregistrer", "Speichern", "Salvar"),
 "cancel": ("Annulla", "Cancel", "Cancelar", "Annuler", "Abbrechen", "Cancelar"),
 "create": ("Crea", "Create", "Crear", "Créer", "Erstellen", "Criar"),
 "language": ("Lingua", "Language", "Idioma", "Langue", "Sprache", "Idioma"),
 "change_master": ("Cambia master password…", "Change master password…", "Cambiar contraseña maestra…", "Changer le mot de passe principal…", "Master-Passwort ändern…", "Alterar senha mestra…"),
 "master_title": ("Master password", "Master password", "Contraseña maestra", "Mot de passe principal", "Master-Passwort", "Senha mestra"),
 "cur_pw": ("Password attuale", "Current password", "Contraseña actual", "Mot de passe actuel", "Aktuelles Passwort", "Senha atual"),
 "new_pw": ("Nuova password", "New password", "Nueva contraseña", "Nouveau mot de passe", "Neues Passwort", "Nova senha"),
 "repeat_new": ("Ripeti la nuova password", "Repeat the new password", "Repite la nueva contraseña", "Répétez le nouveau mot de passe", "Neues Passwort wiederholen", "Repita a nova senha"),
 "pw_changed": ("Password cambiata. I vecchi backup usano ancora quella precedente.", "Password changed. Old backups still use the previous one.", "Contraseña cambiada. Las copias antiguas siguen usando la anterior.", "Mot de passe modifié. Les anciennes sauvegardes utilisent encore l’ancien.", "Passwort geändert. Alte Backups verwenden weiterhin das vorherige.", "Senha alterada. Backups antigos ainda usam a anterior."),
 "save_backup": ("Salva backup", "Save backup", "Guardar copia de seguridad", "Enregistrer la sauvegarde", "Backup speichern", "Salvar backup"),
 "pick_backup": ("Scegli il backup", "Choose the backup", "Elige la copia de seguridad", "Choisissez la sauvegarde", "Backup auswählen", "Escolha o backup"),
 "backup_pw": ("Master password del backup", "Backup’s master password", "Contraseña maestra de la copia", "Mot de passe principal de la sauvegarde", "Master-Passwort des Backups", "Senha mestra do backup"),
 "restore_title": ("Ripristina", "Restore", "Restaurar", "Restaurer", "Wiederherstellen", "Restaurar"),
 # errori del vault
 "err_exists": ("Esiste già un vault.", "A vault already exists.", "Ya existe una caja fuerte.", "Un coffre existe déjà.", "Es existiert bereits ein Tresor.", "Já existe um cofre."),
 "err_notvault": ("Il file non è un vault Claviger.", "This file is not a Claviger vault.", "El archivo no es una caja fuerte de Claviger.", "Ce fichier n’est pas un coffre Claviger.", "Die Datei ist kein Claviger-Tresor.", "O arquivo não é um cofre do Claviger."),
 "err_corrupt": ("Il vault è danneggiato o contiene dati non validi.", "The vault is damaged or contains invalid data.", "La caja fuerte está dañada o contiene datos no válidos.", "Le coffre est endommagé ou contient des données invalides.", "Der Tresor ist beschädigt oder enthält ungültige Daten.", "O cofre está danificado ou contém dados inválidos."),
 "err_wrongpw": ("Password errata o file danneggiato.", "Wrong password or damaged file.", "Contraseña incorrecta o archivo dañado.", "Mot de passe incorrect ou fichier endommagé.", "Falsches Passwort oder beschädigte Datei.", "Senha incorreta ou arquivo danificado."),
 "err_read": ("Impossibile leggere il vault: {detail}", "Cannot read the vault: {detail}", "No se puede leer la caja fuerte: {detail}", "Impossible de lire le coffre : {detail}", "Der Tresor kann nicht gelesen werden: {detail}", "Não foi possível ler o cofre: {detail}"),
 "err_current": ("La password attuale è errata.", "The current password is wrong.", "La contraseña actual es incorrecta.", "Le mot de passe actuel est incorrect.", "Das aktuelle Passwort ist falsch.", "A senha atual está incorreta."),
 "err_short": ("La nuova password deve avere almeno 12 caratteri.", "The new password must be at least 12 characters.", "La nueva contraseña debe tener al menos 12 caracteres.", "Le nouveau mot de passe doit comporter au moins 12 caractères.", "Das neue Passwort muss mindestens 12 Zeichen haben.", "A nova senha deve ter pelo menos 12 caracteres."),
 "err_samefile": ("Scegli un file diverso dal vault.", "Choose a file different from the vault.", "Elige un archivo distinto de la caja fuerte.", "Choisissez un fichier différent du coffre.", "Wähle eine andere Datei als den Tresor.", "Escolha um arquivo diferente do cofre."),
 "err_nomatch": ("Le due password non coincidono.", "The two passwords do not match.", "Las dos contraseñas no coinciden.", "Les deux mots de passe ne correspondent pas.", "Die beiden Passwörter stimmen nicht überein.", "As duas senhas não coincidem."),
}
