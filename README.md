# Gest efekat za Google Meet

Pokazes V znak i pretvoris se u anime verziju sebe. Pesnicom se vracas u normalu.
Efekat ide **samo na tebe**: AI izdvaja tvoju siluetu, a soba iza tebe ostaje prava
(taster `p` ili opcija `--ceo-kadar` stavlja efekat i na pozadinu).
Slika ide u **OBS Virtual Camera**, koju u Meetu biras kao kameru.

## Najbrze (Windows): dvoklik

1. Jednom instaliraj **OBS Studio**, otvori ga, klikni **Start Virtual Camera**, pa **Stop** i zatvori ga.
2. Skini repo (Code > Download ZIP) i raspakuj ga.
3. Dvaput klikni:
   - **`INCODE kacket.bat`**: V znak ti stavi incode kacket na glavu, pesnica ga skida.
   - **`Anime efekat.bat`**: V znak te pretvara u crtani/anime lik.
   - **`Proba bez Meeta.bat`**: isto kao kacket, samo prozor za pregled (za vezbanje).
4. U Google Meetu izaberi kameru **OBS Virtual Camera**.

Prvo pokretanje samo instalira sve sto treba (Python, pakete, modele), pa traje par minuta.

## Instalacija rucno

1. Instaliraj **Python 3.10 ili noviji** (na Windowsu stikliraj "Add Python to PATH").
2. Instaliraj **OBS Studio**. Otvori ga, klikni **Start Virtual Camera**, pa ga zatvori.
   (Ovo samo registruje virtuelnu kameru. OBS posle ne mora da bude upaljen.)
3. U ovom folderu pokreni:

```bash
pip install -r requirements.txt
```

## Pokretanje

```bash
python efekat.py
```

Otvorice se prozor za pregled. U Google Meetu: Podesavanja > Video > Kamera > **OBS Virtual Camera**.

Korisne opcije: `--camera 1` (druga kamera), `--width 960 --height 540` (brze na slabijem racunaru),
`--no-virtual` (samo probaj, bez Meeta), `--ceo-kadar` (efekat i na pozadinu).

## Gestovi

| Gest | Sta radi |
|---|---|
| V znak, drzi ~1 s | Pretvaras se u efekat (krug se siri iz ruke) |
| Pesnica, drzi ~1 s | Gasi efekat, vraca te u normalu |
| Palac gore, drzi ~1 s | Sledeci stil |

Zuti krug u pregledu pokazuje koliko jos treba da drzis gest. Tacke na ruci i tekst vidis samo ti, ne idu u Meet.

Tasteri u prozoru: `q` izlaz, `s` stil, `c` obrisi, `f` ceo efekat, `p` samo ja / i pozadina, `h` sakrij oznake, `m` ogledalo.

## Kacket sa logom kompanije (za intervju)

V znak: kacket padne odozgo na glavu i ostaje dok ne pokazes pesnicu (tada odleti gore).
Kacket je neprovidan, prati glavu (polozaj, velicinu, nagib), a stit se okrece na stranu
u koju gledas. Pokretanje:

```bash
py efekat.py --kacket kacket.png --logo logo.png
```

Drugi kacket: PNG sa providnom pozadinom, slikan malo sa strane (stit udesno), kao `kacket.png`.

## Majica sa logom kompanije

V znak te "obuce" u majicu u boji kompanije sa njihovim logom na grudima, pesnica vraca tvoju odecu.

1. Nadji logo kompanije kao **PNG sa providnom pozadinom** (najbolje sa njihove stranice za medije,
   "press" ili "brand"). Radi i logo na beloj podlozi.
2. Sacuvaj ga u ovaj folder kao `logo.png`.
3. Pokreni (boju zameni bojom kompanije, u obliku #RRGGBB):

```bash
py efekat.py --logo logo.png --boja #1a73e8
```

Bez `--boja` sam bira crnu ili belu majicu, zavisno od toga sta se bolje vidi uz logo.
Sa `--anime` dobijas i majicu i anime stil zajedno.

Logo prati tvoje grudi i sakriva se iza ruke kad je podignes. Najbolje izgleda kad si
u kadru od glave do pola grudi, kao na obicnom video pozivu.

**Ogledalo:** u prozoru za pregled logo citas normalno. U Meetu tvoj sopstveni prikaz je kao ogledalo,
pa tebi logo moze da izgleda okrenuto, ali sagovornici ga vide ispravno.

## Pravi anime izgled (AI model)

Bez modela radi stil "crtani (bez AI)", koji je brz ali je obican filter. Za pravi anime izgled:

1. Na GitHubu nadji projekat **AnimeGANv3** (ili AnimeGANv2) i u njegovim *Releases* skini neki `.onnx` model
   (npr. Hayao, Shinkai ili Portrait sketch varijante).
2. Stavi `.onnx` fajl u folder `models/`.
3. Pokreni ponovo. Model se pojavljuje kao prvi stil, ostale biras palcem gore ili tasterom `s`.

Brzina: sa grafickom karticom (NVIDIA, ili Windows preko DirectML) je glatko. Na samom procesoru AI sloj
kasni par desetinki sekunde za kamerom; smanji `--anime-size 384` ili `256` ako je presporo.
Za NVIDIA ubrzanje: `pip install onnxruntime-gpu`; za bilo koju karticu na Windowsu: `pip install onnxruntime-directml`.

## Potpuna zamena sa AI likom

V znak vec pretvara ceo kadar u odabrani stil. Ako zelis da ti lice postane **neka druga osoba** (deepfake uzivo),
to radi zaseban alat, npr. **Deep-Live-Cam**: ubacis sliku lica, on menja tvoje lice uzivo, a njegov prozor
uhvatis u OBS-u (Window Capture) i pustis kroz OBS Virtual Camera. Treba jaka NVIDIA kartica.
Koristi samo svoje lice ili lice osobe koja je pristala, i reci ljudima na pozivu da je u pitanju efekat.

## Problemi

- **"Virtuelna kamera nije dostupna"**: OBS nije instaliran ili nikad nije pokrenut Start Virtual Camera.
  Na Linuxu treba `v4l2loopback`.
- **Meet ne vidi OBS kameru**: ugasi i upali Meet tab posle pokretanja skripte.
- **Crna slika / pogresna kamera**: probaj `--camera 1`.
- **Ruka se ne prepoznaje**: vise svetla, ruka celom vidljiva u kadru.
- **Efekat "curi" na pozadinu ili ti fali deo tela**: bolje svetlo spreda i pozadina koja nije iste boje kao odeca.
