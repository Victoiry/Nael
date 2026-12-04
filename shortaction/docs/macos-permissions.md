# 🔒 Guide des permissions macOS — ShortAction

ShortAction a besoin d'**une seule** permission pour écouter vos raccourcis
partout sur le système. Il n'en demande jamais d'autre, n'envoie aucune
donnée et ne modifie jamais votre clavier.

## 1. « Suivi de la saisie » (Input Monitoring)

C'est la permission qui autorise une application à *recevoir* les événements
du clavier système (API `CGEventTap`, service TCC
`kTCCServiceListenEvent`).

**Accord manuel :**

1. Ouvrir **Réglages Système → Confidentialité et sécurité → Suivi de la
   saisie** ;
2. ajouter **ShortAction** (ou votre terminal si vous lancez `python main.py`) ;
3. relancer ShortAction.

**Depuis l'app :** Paramètres → Avancé → *Permissions macOS* → « Vérifier la
permission » puis « Demander la permission » (ouvre la fenêtre système).

> ShortAction utilise le tap en **écoute seule** : il lit les touches pour
> détecter vos raccourcis, il ne les bloque ni ne les réécrit jamais.

## 2. Entrée sécurisée (Secure Input) — expliqué

Quand un champ de mot de passe est actif (ou un gestionnaire de mots de
passe), macOS **coupe silencieusement tous les event taps** : ShortAction ne
reçoit plus aucune touche. C'est voulu par Apple, et c'est une protection :
rien de ce que vous tapez (mots de passe, codes 2FA…) ne peut être vu par
ShortAction.

- ShortAction détecte cette situation et affiche un avertissement
  (réglable : Paramètres → Clavier) ;
- la capture « revient d'elle-même » quand le champ sécurisé disparaît ;
- aucune action n'est requise de votre part.

Vérifier dans le Terminal :

```bash
ioreg -l -d 1 -w 0 -k IOConsoleUsers | grep kCGSSessionSecureInputPID
```

(Valeur `= 0` ou absente → pas d'entrée sécurisée.)

## 3. « Le tap se désactive tout seul »

macOS peut désactiver un event tap si l'application semble trop lente
(`kCGEventTapDisabledByTimeout`). ShortAction réactive le tap
automatiquement dès que le système le signale. Si le problème persiste :
relancez l'app, ou réaccordez la permission.

## 4. Après avoir recompilé l'app

Chaque compilation (PyInstaller) **change l'identité du binaire** : macOS
révoque alors la permission. Il faut la réaccorder une fois (étape 1).
C'est une protection anti-usurpation d'Apple, pas un bug de ShortAction.

## 5. Confidentialité — résumé

| Ce que ShortAction fait | Ce qu'il ne fait jamais |
|---|---|
| écoute les touches pour détecter *vos* raccourcis | bloquer, remapper ou réécrire vos touches |
| lit le nom de l'app au premier plan (conditions) | lire le contenu de vos champs |
| stocke tout en local (JSON) | envoyer quoi que ce soit sur le réseau |
| respecte l'entrée sécurisée | forcer ou contourner la sécurité macOS |