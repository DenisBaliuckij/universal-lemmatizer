# Lemmatizers: one abstract, readable module per supported language

1528 languages: 1263 rule-based (from lingua-rules) and 265 built from verified seed pairs. Each module is standalone (Python standard library only) and is written like a grammar: **LEMMAS** (the lexicon with categories), **RULES** (the smallest set of abstract paradigm rules `form ending -> lemma ending (category)` that explains the generated paradigm), **EXCEPTIONS** (only forms the rules cannot explain) and **GUESS** (whether rules may be applied to words outside the lexicon, decided by a self-check). The docstring of each module explains the procedure and lists its test results.

## How to find the lemmatizer of a language

- **File name = ISO 639-3 code:** `lemmatizers/<iso639-3>.py`, e.g. `rus.py` (Russian), `deu.py` (German), `tam.py` (Tamil). Dialects and historical stages: `<iso639-3>_<variant>.py`, e.g. `fra_acadian.py`, `ita_hist.py`.
- **Any other code or a name:** `python lemmatizers/find.py ru` (ISO 639-1), `... swa` (macrolanguage -> its member language, here `swh.py`), `... Russian` (name). In Python: `import find; lem = find.load("ru"); lem.lemmatize("...")`.
- **Machine-readable index:** `lemmatizers/_index.json`.
- No file for a language = not supported yet (no lingua-rules grammar and no seeds).

Run one: `python lemmatizers/rus.py "мальчики читали книги"`.

## Tests (every module)

- **golden**: lingua-rules paradigm tests, 1225 languages, mean 0.932.
- **ud**: real text (Universal Dependencies, up to 3,000 words, all parts of speech), 122 languages: module 0.582, leaving words unchanged 0.584, live service 0.581.
- **seedgold**: held-out gold of seed languages, 248 languages: module 0.000, leaving words unchanged 0.000.
- **paradigm**: every form the grammar generates (should be 1.0).

Honest picture: 1389 of 1528 languages have fewer than 50 lemmas; guessing for unknown words passes its self-check in 164. For most languages the lemmatizer only knows the words its grammar lists. Regenerate with `tools/export_lemmatizers.py` + `tools/lemmatizers_catalog.py` after lingua-rules changes.

| language | module | ISO 639-3 | kind | lemmas | rules | exceptions | guess | golden | ud (identity) | seedgold |
|---|---|---|---|---:|---:|---:|---|---:|---|---:|
| Aari | [aiw.py](aiw.py) | aiw | rules | 11 | 3 | 61 | off | 1.0 |  |  |
| Abadi | [kbt.py](kbt.py) | kbt | seeds | 8 | 2 | 1 | off |  |  | 0.0 |
| Abau | [aau.py](aau.py) | aau | rules | 7 | 1 | 6 | off | 1.0 |  |  |
| Abawiri | [flh.py](flh.py) | flh | rules | 5 | 0 | 9 | off | 1.0 |  |  |
| Abaza | [abq.py](abq.py) | abq | rules | 2 | 0 | 10 | off |  | 0.304 (0.304) |  |
| Abidji | [abi.py](abi.py) | abi | rules | 2 | 0 | 8 | off | 1.0 |  |  |
| Abinomn | [bsa.py](bsa.py) | bsa | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Abkhaz | [abk.py](abk.py) | abk | rules | 53 | 6 | 47 | suffix | 0.908 | 0.05 (0.05) |  |
| Abui | [abz.py](abz.py) | abz | rules | 3 | 1 | 4 | off | 1.0 |  |  |
| Abure | [abu.py](abu.py) | abu | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Abzakh (West Circassian) | [ady.py](ady.py) | ady | rules | 3 | 0 | 22 | off | 1.0 |  |  |
| Abé | [aba.py](aba.py) | aba | rules | 3 | 0 | 18 | off | 1.0 |  |  |
| Acehnese | [ace.py](ace.py) | ace | rules | 12 | 0 | 2 | off | 0.941 |  |  |
| Achi | [acr.py](acr.py) | acr | rules | 15 | 2 | 17 | off | 1.0 |  |  |
| Adang | [adn.py](adn.py) | adn | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Adi | [adi.py](adi.py) | adi | rules | 6 | 4 | 18 | off | 0.744 |  |  |
| Afar | [aar.py](aar.py) | aar | rules | 66 | 7 | 259 | off | 0.962 |  |  |
| Afrikaans | [afr.py](afr.py) | afr | rules | 2 | 0 | 5 | off | 1.0 | 0.767 (0.822) |  |
| Agarabi | [agd.py](agd.py) | agd | rules | 2 | 0 | 6 | off | 1.0 |  |  |
| Aghu | [ahh.py](ahh.py) | ahh | rules | 20 | 18 | 59 | suffix | 1.0 |  |  |
| Aghwan | [xag.py](xag.py) | xag | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Aguaruna | [agr.py](agr.py) | agr | rules | 59 | 5 | 77 | off | 0.741 |  |  |
| Agul | [agx.py](agx.py) | agx | rules | 47 | 72 | 214 | off | 0.974 |  |  |
| Agutaynen | [agn.py](agn.py) | agn | rules | 10 | 0 | 21 | off | 1.0 |  |  |
| Ahamb | [ahb.py](ahb.py) | ahb | rules | 13 | 0 | 8 | off | 1.0 |  |  |
| Ahom | [aho.py](aho.py) | aho | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Ahtena | [aht.py](aht.py) | aht | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ainu | [aib.py](aib.py) | aib | rules | 27 | 1 | 9 | suffix | 1.0 |  |  |
| Aja (Benin) | [ajg.py](ajg.py) | ajg | rules | 2 | 0 | 8 | off | 1.0 |  |  |
| Akan | [aka.py](aka.py) | aka | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Akateko | [knj.py](knj.py) | knj | rules | 36 | 4 | 161 | off | 0.705 |  |  |
| Akkadian | [akk.py](akk.py) | akk | rules | 86 | 23 | 259 | suffix-keep-lemma-endings | 0.686 | 0.71 (0.711) |  |
| Akkala Saami | [sia.py](sia.py) | sia | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Aklanon | [akl.py](akl.py) | akl | rules | 19 | 0 | 45 | off | 0.985 |  |  |
| Akuntsu | [aqz.py](aqz.py) | aqz | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Alabama | [akz.py](akz.py) | akz | rules | 25 | 11 | 87 | off | 0.968 |  |  |
| Alamblak | [amp.py](amp.py) | amp | rules | 12 | 1 | 68 | off | 0.886 |  |  |
| Alawa | [alh.py](alh.py) | alh | rules | 12 | 1 | 31 | off | 1.0 |  |  |
| Albanian | [rmy.py](rmy.py) | rmy | rules | 40 | 16 | 273 | off | 0.945 |  |  |
| Albanian (Arbëreshë) | [als.py](als.py) | als | rules | 6 | 0 | 12 | off | 0.533 |  |  |
| Aleut | [ale.py](ale.py) | ale | rules | 43 | 9 | 105 | off | 0.655 |  |  |
| Algerian Arabic | [arq.py](arq.py) | arq | rules | 28 | 8 | 87 | off | 0.935 |  |  |
| Algonquin | [alq.py](alq.py) | alq | rules | 67 | 13 | 62 | suffix-keep-lemma-endings | 0.935 |  |  |
| Alutor | [alr.py](alr.py) | alr | rules | 6 | 8 | 23 | off | 1.0 |  |  |
| Ambai | [amk.py](amk.py) | amk | rules | 9 | 3 | 16 | off | 1.0 |  |  |
| Ambel | [wgo.py](wgo.py) | wgo | rules | 15 | 4 | 78 | off | 0.903 |  |  |
| Amdo Tibetan | [adx.py](adx.py) | adx | rules | 15 | 5 | 13 | off | 1.0 |  |  |
| Amele | [aey.py](aey.py) | aey | rules | 72 | 56 | 130 | suffix | 0.687 |  |  |
| American Sign Language | [ase.py](ase.py) | ase | rules | 2 | 0 | 0 | off | 1.0 |  |  |
| Amharic | [amh.py](amh.py) | amh | rules | 39 | 0 | 168 | off | 0.605 |  |  |
| Amis | [ami.py](ami.py) | ami | rules | 6 | 0 | 0 | off | 1.0 |  |  |
| Amri Karbi | [ajz.py](ajz.py) | ajz | rules | 6 | 1 | 11 | off | 1.0 |  |  |
| Amurdak | [amg.py](amg.py) | amg | rules | 3 | 0 | 18 | off | 0.74 |  |  |
| Aneityum | [aty.py](aty.py) | aty | rules | 19 | 0 | 22 | off | 1.0 |  |  |
| Ao Naga | [njo.py](njo.py) | njo | rules | 8 | 0 | 27 | off | 0.889 |  |  |
| Apalaí | [apy.py](apy.py) | apy | rules | 5 | 0 | 11 | off | 1.0 |  |  |
| Apinayé | [apn.py](apn.py) | apn | rules | 2 | 0 | 7 | off | 1.0 |  |  |
| Apurinã | [apu.py](apu.py) | apu | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Arabana-Wangkangurru | [wgg.py](wgg.py) | wgg | rules | 19 | 7 | 29 | suffix | 0.987 |  |  |
| Arabela | [arl.py](arl.py) | arl | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Arabic | [arb.py](arb.py) | arb | rules | 91 | 2 | 188 | off | 0.497 |  |  |
| Aragonese | [arg.py](arg.py) | arg | rules | 28 | 101 | 260 | suffix | 1.0 |  |  |
| Aramaic | [cld.py](cld.py) | cld | rules | 153 | 21 | 205 | suffix | 0.858 |  |  |
| Arammba | [stk.py](stk.py) | stk | rules | 3 | 0 | 3 | off | 1.0 |  |  |
| Arapaho | [arp.py](arp.py) | arp | rules | 4 | 0 | 13 | off | 1.0 |  |  |
| Arapesh | [aon.py](aon.py) | aon | rules | 25 | 2 | 16 | off | 1.0 |  |  |
| Arawak | [arw.py](arw.py) | arw | rules | 21 | 0 | 0 | off | 1.0 |  |  |
| Archi | [aqc.py](aqc.py) | aqc | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Argobba | [agj.py](agj.py) | agj | rules | 60 | 2 | 135 | off | 0.712 |  |  |
| Arguni | [agf.py](agf.py) | agf | rules | 8 | 0 | 45 | off | 1.0 |  |  |
| Arhuaco | [arh.py](arh.py) | arh | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ari | [aac.py](aac.py) | aac | rules | 20 | 10 | 286 | off | 0.935 |  |  |
| Armenian | [hye.py](hye.py) | hye | rules | 49 | 36 | 186 | suffix | 0.98 | 0.467 (0.439) |  |
| Aromanian | [rup.py](rup.py) | rup | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Arpitan | [frp.py](frp.py) | frp | seeds | 8 | 3 | 0 | off |  |  | 0.0 |
| Asháninka | [cni.py](cni.py) | cni | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Assamese | [asm.py](asm.py) | asm | seeds | 8 | 3 | 1 | off |  |  |  |
| Assiniboine | [asb.py](asb.py) | asb | rules | 34 | 3 | 69 | off | 0.955 |  |  |
| Assyrian | [aii.py](aii.py) | aii | rules | 18 | 2 | 18 | off | 1.0 | 0.951 (0.951) |  |
| Asturian | [ast.py](ast.py) | ast | rules | 18 | 20 | 22 | suffix | 1.0 |  |  |
| Asurini do Xingu | [asn.py](asn.py) | asn | rules | 34 | 0 | 126 | off | 0.898 |  |  |
| Au | [avt.py](avt.py) | avt | rules | 9 | 8 | 16 | off | 1.0 |  |  |
| Aulua | [aul.py](aul.py) | aul | rules | 1 | 0 | 6 | off | 1.0 |  |  |
| Aushi | [auh.py](auh.py) | auh | rules | 2 | 0 | 8 | off | 1.0 |  |  |
| Avar | [ava.py](ava.py) | ava | rules | 38 | 9 | 154 | suffix | 0.914 |  |  |
| Avava | [tmb.py](tmb.py) | tmb | rules | 15 | 5 | 9 | suffix | 1.0 |  |  |
| Awa Pit | [kwi.py](kwi.py) | kwi | rules | 14 | 1 | 34 | off | 0.872 |  |  |
| Awad Bing | [bcu.py](bcu.py) | bcu | rules | 1 | 0 | 1 | off | 1.0 |  |  |
| Awing | [azo.py](azo.py) | azo | rules | 8 | 0 | 12 | off | 1.0 |  |  |
| Awiyaana | [auy.py](auy.py) | auy | rules | 1 | 0 | 7 | off | 1.0 |  |  |
| Awjila Berber | [auj.py](auj.py) | auj | rules | 120 | 10 | 114 | suffix | 0.892 |  |  |
| Awtuw | [kmn.py](kmn.py) | kmn | rules | 1 | 0 | 7 | off | 1.0 |  |  |
| aym | [aym.py](aym.py) | aym | seeds | 8 | 2 | 1 | off |  |  | 0.0 |
| Aymara | [ayc.py](ayc.py) | ayc | rules | 9 | 3 | 6 | off | 0.917 |  |  |
| Ayoreo | [ayo.py](ayo.py) | ayo | rules | 34 | 1 | 24 | off | 0.603 |  |  |
| Ayta Abenlen | [abp.py](abp.py) | abp | rules | 9 | 0 | 21 | off | 0.968 |  |  |
| aze | [aze.py](aze.py) | aze | seeds | 8 | 2 | 2 | off |  |  | 0.0 |
| Azerbaijani | [slq.py](slq.py) | slq | rules | 4 | 7 | 18 | off | 1.0 |  |  |
| Baatonum | [bba.py](bba.py) | bba | seeds | 8 | 2 | 2 | off |  |  | 0.0 |
| Baba Malay | [mbf.py](mbf.py) | mbf | rules | 6 | 0 | 1 | off | 1.0 |  |  |
| Babatana | [baa.py](baa.py) | baa | rules | 3 | 0 | 18 | off | 1.0 |  |  |
| Bafanji | [bfj.py](bfj.py) | bfj | rules | 2 | 0 | 2 | off |  |  |  |
| Bafoussam | [bbj.py](bbj.py) | bbj | rules | 4 | 0 | 6 | off | 0.667 |  |  |
| Bagandji | [drl.py](drl.py) | drl | rules | 29 | 19 | 44 | suffix-keep-lemma-endings | 0.982 |  |  |
| Bagri | [bgq.py](bgq.py) | bgq | rules | 13 | 0 | 29 | off | 0.9 |  |  |
| Bakairí | [bkq.py](bkq.py) | bkq | rules | 7 | 0 | 6 | off | 1.0 |  |  |
| Balantak | [blz.py](blz.py) | blz | rules | 15 | 0 | 42 | off | 1.0 |  |  |
| Balinese | [ban.py](ban.py) | ban | seeds | 8 | 0 | 8 | off |  |  |  |
| Balochi | [bgp.py](bgp.py) | bgp | rules | 2 | 0 | 53 | off | 1.0 |  |  |
| Bambalang | [bmo.py](bmo.py) | bmo | rules | 4 | 0 | 21 | off | 1.0 |  |  |
| Bambara | [bam.py](bam.py) | bam | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Bamunka | [bvm.py](bvm.py) | bvm | rules | 10 | 0 | 55 | off | 1.0 |  |  |
| Bandi | [bza.py](bza.py) | bza | rules | 8 | 0 | 31 | off | 0.816 |  |  |
| Bangala | [bxg.py](bxg.py) | bxg | rules | 9 | 0 | 21 | off | 1.0 |  |  |
| Bangime | [dba.py](dba.py) | dba | rules | 65 | 13 | 55 | suffix | 0.988 |  |  |
| Bantawa | [bap.py](bap.py) | bap | rules | 19 | 0 | 124 | off | 0.67 |  |  |
| Bao'an Tu | [peh.py](peh.py) | peh | rules | 20 | 3 | 9 | suffix | 1.0 | 0.798 (0.854) |  |
| Barai | [bbb.py](bbb.py) | bbb | rules | 3 | 0 | 3 | off | 1.0 |  |  |
| Baraïn | [bva.py](bva.py) | bva | rules | 7 | 2 | 10 | off | 1.0 |  |  |
| Barbareño Chumash | [boi.py](boi.py) | boi | rules | 15 | 1 | 62 | suffix | 1.0 |  |  |
| Bardi | [bcj.py](bcj.py) | bcj | rules | 10 | 0 | 31 | off | 0.549 |  |  |
| Bargam | [mlp.py](mlp.py) | mlp | rules | 22 | 0 | 34 | off | 0.773 |  |  |
| Bari | [mot.py](mot.py) | mot | rules | 12 | 3 | 14 | off | 1.0 |  |  |
| Bariai | [bch.py](bch.py) | bch | rules | 4 | 5 | 11 | off | 1.0 |  |  |
| Barupu | [bpe.py](bpe.py) | bpe | rules | 3 | 0 | 17 | off | 1.0 |  |  |
| Bashkir | [bak.py](bak.py) | bak | rules | 22 | 11 | 83 | off | 0.927 |  |  |
| Basque | [eus.py](eus.py) | eus | rules | 24 | 5 | 245 | off | 0.875 | 0.44 (0.438) |  |
| Batad Ifugao | [ifb.py](ifb.py) | ifb | rules | 4 | 1 | 4 | off | 1.0 |  |  |
| Batak Toba | [bbc.py](bbc.py) | bbc | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Batuley | [bay.py](bay.py) | bay | rules | 2 | 0 | 8 | off | 1.0 |  |  |
| Baure | [brg.py](brg.py) | brg | rules | 16 | 1 | 18 | suffix | 0.977 |  |  |
| Bavarian | [bar.py](bar.py) | bar | seeds | 8 | 3 | 1 | off |  |  | 0.0 |
| Bayung | [bhj.py](bhj.py) | bhj | rules | 12 | 5 | 36 | suffix | 1.0 |  |  |
| Beaver | [bea.py](bea.py) | bea | rules | 108 | 24 | 49 | suffix | 1.0 |  |  |
| Beja | [bej.py](bej.py) | bej | rules | 33 | 16 | 113 | off | 0.498 | 0.0 (0.0) |  |
| Belarusian | [bel.py](bel.py) | bel | rules | 129 | 102 | 289 | off | 0.977 | 0.373 (0.364) |  |
| Belep | [yly.py](yly.py) | yly | rules | 1 | 0 | 10 | off | 1.0 |  |  |
| Bemba (Zambia) | [bem.py](bem.py) | bem | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Bena | [vor.py](vor.py) | vor | rules | 27 | 0 | 129 | off | 0.641 |  |  |
| Bendi | [bct.py](bct.py) | bct | rules | 8 | 0 | 18 | off | 1.0 |  |  |
| Beng | [nhb.py](nhb.py) | nhb | rules | 3 | 0 | 1 | off | 1.0 |  |  |
| Benga | [bng.py](bng.py) | bng | rules | 4 | 0 | 16 | off | 0.963 |  |  |
| Bengali | [ben.py](ben.py) | ben | rules | 69 | 81 | 346 | off | 0.912 | 0.722 (0.722) |  |
| Berik | [bkl.py](bkl.py) | bkl | rules | 7 | 1 | 7 | off | 0.895 |  |  |
| Betawi | [bew.py](bew.py) | bew | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Betta Kurumba | [xub.py](xub.py) | xub | rules | 60 | 27 | 118 | off | 0.992 |  |  |
| Bhaktapur Newari | [new.py](new.py) | new | rules | 20 | 6 | 35 | off | 0.981 |  |  |
| Bhojpuri | [bho.py](bho.py) | bho | rules | 14 | 8 | 55 | off | 0.955 | 0.863 (0.898) |  |
| Bhunjia | [bhu.py](bhu.py) | bhu | rules | 4 | 0 | 4 | off | 1.0 |  |  |
| Biak | [bhw.py](bhw.py) | bhw | rules | 67 | 5 | 205 | suffix | 0.909 |  |  |
| Biblical Aramaic | [arc.py](arc.py) | arc | rules | 24 | 6 | 151 | off | 0.791 |  |  |
| Bicolano | [bcl.py](bcl.py) | bcl | rules | 3 | 0 | 16 | off | 1.0 |  |  |
| Big Nambas | [nmb.py](nmb.py) | nmb | rules | 4 | 0 | 16 | off | 1.0 |  |  |
| Bih | [ibh.py](ibh.py) | ibh | rules | 1 | 0 | 4 | off | 1.0 |  |  |
| Bijogo | [bjg.py](bjg.py) | bjg | rules | 8 | 1 | 10 | off | 1.0 |  |  |
| Bilaspuri | [kfs.py](kfs.py) | kfs | rules | 20 | 9 | 34 | off | 0.955 |  |  |
| Bilin | [byn.py](byn.py) | byn | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Bilinara | [nbj.py](nbj.py) | nbj | rules | 57 | 3 | 4 | suffix | 0.934 |  |  |
| Biloxi | [bll.py](bll.py) | bll | rules | 2 | 0 | 3 | off | 1.0 |  |  |
| Binandere | [bhg.py](bhg.py) | bhg | rules | 10 | 2 | 8 | off | 1.0 |  |  |
| Bini | [bin.py](bin.py) | bin | rules | 31 | 10 | 38 | suffix | 1.0 |  |  |
| Bininj Kun-Wok | [gup.py](gup.py) | gup | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Biri | [bzr.py](bzr.py) | bzr | rules | 7 | 6 | 12 | off | 1.0 |  |  |
| Bislama | [bis.py](bis.py) | bis | rules | 3 | 0 | 9 | off | 1.0 |  |  |
| Blang | [blr.py](blr.py) | blr | rules | 3 | 0 | 6 | off | 1.0 |  |  |
| bnl | [bnl.py](bnl.py) | bnl | rules | 37 | 7 | 44 | off | 1.0 |  |  |
| Bobo | [ngc.py](ngc.py) | ngc | rules | 41 | 4 | 28 | off | 0.848 |  |  |
| Bobo (Tansila dialect) | [bbo.py](bbo.py) | bbo | rules | 6 | 0 | 6 | off | 1.0 |  |  |
| Bohtan Neo-Aramaic | [bhn.py](bhn.py) | bhn | rules | 35 | 4 | 79 | off | 0.993 |  |  |
| Bola | [bnp.py](bnp.py) | bnp | rules | 4 | 0 | 12 | off | 1.0 |  |  |
| Bole | [bol.py](bol.py) | bol | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Bolgo | [bvo.py](bvo.py) | bvo | rules | 172 | 22 | 76 | suffix | 1.0 |  |  |
| Bora | [boa.py](boa.py) | boa | rules | 34 | 2 | 36 | off | 0.889 |  |  |
| Bororo | [bor.py](bor.py) | bor | rules | 14 | 1 | 43 | off | 0.885 | 0.505 (0.509) |  |
| Brahui | [brh.py](brh.py) | brh | rules | 44 | 18 | 125 | suffix | 0.947 | 0.585 (0.588) |  |
| Braj | [bra.py](bra.py) | bra | seeds | 8 | 1 | 3 | off |  |  |  |
| Brao | [brb.py](brb.py) | brb | rules | 1 | 0 | 12 | off |  |  |  |
| Breton | [bre.py](bre.py) | bre | rules | 47 | 24 | 227 | off | 0.986 | 0.647 (0.636) |  |
| Bribri | [bzd.py](bzd.py) | bzd | rules | 25 | 1 | 16 | suffix | 0.892 |  |  |
| Brokskat | [bkk.py](bkk.py) | bkk | rules | 7 | 1 | 10 | off | 0.833 |  |  |
| Bu: | [zbu.py](zbu.py) | zbu | rules | 3 | 0 | 19 | off | 1.0 |  |  |
| bua | [bua.py](bua.py) | bua | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Bubi | [buw.py](buw.py) | buw | rules | 40 | 0 | 79 | off | 0.981 |  |  |
| Budu | [buu.py](buu.py) | buu | rules | 22 | 13 | 5 | suffix | 1.0 |  |  |
| Budukh | [bdk.py](bdk.py) | bdk | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Buduma | [bdm.py](bdm.py) | bdm | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Bugis | [bug.py](bug.py) | bug | rules | 3 | 0 | 15 | off | 1.0 |  |  |
| Buglere | [sab.py](sab.py) | sab | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Bukawa | [buk.py](buk.py) | buk | rules | 6 | 0 | 19 | off | 1.0 |  |  |
| Bukiyip | [ape.py](ape.py) | ape | rules | 1 | 0 | 12 | off | 1.0 |  |  |
| Bulgarian | [bul.py](bul.py) | bul | rules | 147 | 52 | 211 | off | 0.781 | 0.557 (0.513) |  |
| Bullom So | [buy.py](buy.py) | buy | rules | 3 | 0 | 2 | off | 1.0 |  |  |
| Bunan | [bfu.py](bfu.py) | bfu | rules | 17 | 2 | 18 | off | 0.684 |  |  |
| Bunaq | [bfn.py](bfn.py) | bfn | rules | 11 | 0 | 39 | off | 1.0 |  |  |
| Bunganditj | [xbg.py](xbg.py) | xbg | rules | 8 | 4 | 36 | off | 1.0 |  |  |
| Bunoge | [dgb.py](dgb.py) | dgb | rules | 10 | 2 | 15 | suffix | 1.0 |  |  |
| Bunun | [bnn.py](bnn.py) | bnn | rules | 3 | 0 | 2 | off | 1.0 |  |  |
| Bura | [bwr.py](bwr.py) | bwr | rules | 4 | 0 | 14 | off | 0.75 |  |  |
| Burarra | [bvr.py](bvr.py) | bvr | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Burmese | [mya.py](mya.py) | mya | rules | 2 | 0 | 0 | off |  |  |  |
| Burushaski | [bsk.py](bsk.py) | bsk | rules | 59 | 7 | 82 | off | 0.79 |  |  |
| Buryat | [bxm.py](bxm.py) | bxm | rules | 11 | 6 | 60 | off | 0.929 |  |  |
| Buwal | [bhs.py](bhs.py) | bhs | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Buyang (Paha dialect) | [yha.py](yha.py) | yha | rules | 6 | 0 | 3 | off | 1.0 |  |  |
| C'lela | [dri.py](dri.py) | dri | rules | 33 | 0 | 30 | off | 0.561 |  |  |
| Caac | [msq.py](msq.py) | msq | rules | 5 | 0 | 32 | off | 0.8 |  |  |
| Cabécar | [cjp.py](cjp.py) | cjp | rules | 3 | 0 | 29 | off | 0.935 |  |  |
| Caló | [rmq.py](rmq.py) | rmq | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Cameroonian Pidgin | [wes.py](wes.py) | wes | rules | 9 | 0 | 5 | off | 0.529 |  |  |
| Canela Apãniekrá | [ram.py](ram.py) | ram | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Caning | [shj.py](shj.py) | shj | rules | 93 | 43 | 96 | suffix | 0.98 |  |  |
| Cantonese | [yue.py](yue.py) | yue | rules | 2 | 1 | 0 | off | 1.0 | 0.942 (0.946) |  |
| Cape Verdean Creole | [kea.py](kea.py) | kea | rules | 12 | 0 | 13 | off | 0.676 |  |  |
| Cappadocian Greek | [cpg.py](cpg.py) | cpg | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Carib | [car.py](car.py) | car | rules | 34 | 9 | 15 | suffix | 1.0 |  |  |
| Cassubian | [csb.py](csb.py) | csb | rules | 21 | 13 | 87 | off | 0.902 |  |  |
| Cavineña | [cav.py](cav.py) | cav | rules | 9 | 3 | 54 | off | 1.0 |  |  |
| Cayuga | [cay.py](cay.py) | cay | rules | 19 | 1 | 110 | off | 0.971 |  |  |
| Cebuano | [ceb.py](ceb.py) | ceb | rules | 15 | 0 | 39 | off | 1.0 | 0.691 (0.678) |  |
| Central Alaskan Yupik | [esu.py](esu.py) | esu | seeds | 8 | 1 | 1 | off |  |  | 0.0 |
| Central Alemannic | [gsw.py](gsw.py) | gsw | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Central Carrier | [crx.py](crx.py) | crx | rules | 4 | 1 | 10 | off | 1.0 |  |  |
| Central Pashto | [pst.py](pst.py) | pst | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Central Siberian Yupik | [ess.py](ess.py) | ess | rules | 22 | 4 | 134 | off | 0.805 | 0.345 (0.347) |  |
| Chadian Arabic | [shu.py](shu.py) | shu | rules | 10 | 0 | 34 | off | 0.556 |  |  |
| Chagatai | [chg.py](chg.py) | chg | rules | 3 | 0 | 72 | off | 0.778 |  |  |
| Chamorro | [cha.py](cha.py) | cha | rules | 31 | 5 | 81 | off | 0.705 |  |  |
| Changana | [tso.py](tso.py) | tso | rules | 4 | 0 | 22 | off | 1.0 |  |  |
| Chatino (Teotepec) | [cya.py](cya.py) | cya | rules | 1 | 0 | 1 | off | 1.0 |  |  |
| Chavacano | [cbk.py](cbk.py) | cbk | seeds | 8 | 1 | 2 | off |  |  | 0.0 |
| Chechen | [che.py](che.py) | che | rules | 33 | 41 | 216 | suffix | 0.966 | 0.383 (0.401) |  |
| Cheke Holo | [mrn.py](mrn.py) | mrn | rules | 10 | 3 | 7 | off | 1.0 |  |  |
| Cherokee | [chr.py](chr.py) | chr | rules | 9 | 0 | 33 | off | 0.5 |  |  |
| Cheyenne | [chy.py](chy.py) | chy | rules | 15 | 3 | 9 | off | 1.0 |  |  |
| Chibcha | [chb.py](chb.py) | chb | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Chichicapan Zapotec | [zpv.py](zpv.py) | zpv | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Chichimeca-Jonaz | [pei.py](pei.py) | pei | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Chickasaw | [cic.py](cic.py) | cic | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Chimalapa Zoque | [zoh.py](zoh.py) | zoh | rules | 2 | 1 | 0 | off |  |  |  |
| Chimariko | [cid.py](cid.py) | cid | rules | 5 | 0 | 9 | off | 1.0 |  |  |
| Chinali | [cih.py](cih.py) | cih | rules | 7 | 0 | 68 | off | 1.0 |  |  |
| Chinese | [och.py](och.py) | och | rules | 5 | 0 | 10 | off | 1.0 |  |  |
| Chintang | [ctn.py](ctn.py) | ctn | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Chipewyan | [chp.py](chp.py) | chp | rules | 5 | 0 | 12 | off | 1.0 |  |  |
| Chitral Kalasha | [kls.py](kls.py) | kls | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Choctaw | [cho.py](cho.py) | cho | rules | 10 | 0 | 35 | off | 1.0 |  |  |
| Choguita Rarámuri | [tar.py](tar.py) | tar | rules | 10 | 3 | 22 | off | 0.68 |  |  |
| Chol | [ctu.py](ctu.py) | ctu | rules | 9 | 3 | 1 | off | 1.0 |  |  |
| Chuj | [cac.py](cac.py) | cac | rules | 4 | 0 | 17 | off | 0.857 |  |  |
| Chukchi | [ckt.py](ckt.py) | ckt | rules | 23 | 0 | 98 | off | 0.963 | 0.0 (0.0) |  |
| Chumash (Ventureño) | [veo.py](veo.py) | veo | rules | 6 | 1 | 19 | off | 1.0 |  |  |
| Chácobo | [cao.py](cao.py) | cao | rules | 5 | 2 | 3 | off | 1.0 |  |  |
| Cicipu | [awc.py](awc.py) | awc | rules | 30 | 4 | 64 | off | 1.0 |  |  |
| Cimbrian | [cim.py](cim.py) | cim | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Classical Ch'olti' | [caa.py](caa.py) | caa | rules | 8 | 0 | 49 | off | 0.882 |  |  |
| Classical Chinese | [lzh.py](lzh.py) | lzh | rules | 1 | 0 | 0 | off |  | 0.985 (0.985) |  |
| Classical Nahuatl | [nci.py](nci.py) | nci | rules | 2 | 0 | 2 | off | 1.0 |  |  |
| Classical Syriac | [syc.py](syc.py) | syc | seeds | 8 | 0 | 8 | off |  |  |  |
| Classical Tibetan | [xct.py](xct.py) | xct | rules | 6 | 1 | 8 | off | 1.0 |  |  |
| Coeur d'Alene | [crd.py](crd.py) | crd | rules | 8 | 0 | 45 | off | 1.0 |  |  |
| Cogui | [kog.py](kog.py) | kog | rules | 5 | 0 | 16 | off | 1.0 |  |  |
| Comox | [coo.py](coo.py) | coo | rules | 10 | 1 | 12 | off | 1.0 |  |  |
| Congo Swahili | [swc.py](swc.py) | swc | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Continental Southern Italian | [nap.py](nap.py) | nap | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Coptic | [cop.py](cop.py) | cop | rules | 2 | 0 | 9 | off | 1.0 | 0.631 (0.631) |  |
| Cornish | [cor.py](cor.py) | cor | rules | 53 | 61 | 228 | suffix-keep-lemma-endings | 0.981 |  |  |
| cre | [cre.py](cre.py) | cre | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Cree | [ojs.py](ojs.py) | ojs | rules | 13 | 1 | 75 | off | 0.602 |  |  |
| Cree (Plains) | [crk.py](crk.py) | crk | rules | 6 | 0 | 24 | off | 1.0 |  |  |
| Creek (Muscogee) | [mus.py](mus.py) | mus | rules | 25 | 6 | 8 | off | 1.0 |  |  |
| Cubeo | [cub.py](cub.py) | cub | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Cumanagoto | [cuo.py](cuo.py) | cuo | rules | 7 | 0 | 47 | off | 0.933 |  |  |
| Cupeño | [cup.py](cup.py) | cup | rules | 39 | 6 | 32 | off | 1.0 |  |  |
| Cuvok | [cuv.py](cuv.py) | cuv | rules | 6 | 0 | 13 | off | 0.636 |  |  |
| Cuwabo | [chw.py](chw.py) | chw | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Cypriot Arabic | [acy.py](acy.py) | acy | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Czech | [ces.py](ces.py) | ces | rules | 55 | 40 | 303 | off | 0.986 | 0.467 (0.44) |  |
| Daai Chin | [dao.py](dao.py) | dao | rules | 1 | 0 | 8 | off | 1.0 |  |  |
| Daakaka | [bpa.py](bpa.py) | bpa | rules | 4 | 0 | 42 | off | 1.0 |  |  |
| Dafla | [dap.py](dap.py) | dap | rules | 4 | 1 | 30 | off | 0.974 |  |  |
| Dagaare | [dgi.py](dgi.py) | dgi | rules | 34 | 5 | 39 | suffix-keep-lemma-endings | 0.927 |  |  |
| Dagbani | [dag.py](dag.py) | dag | rules | 5 | 0 | 2 | off | 1.0 |  |  |
| Dagik | [dec.py](dec.py) | dec | rules | 14 | 2 | 39 | off | 0.963 |  |  |
| Dagur | [dta.py](dta.py) | dta | rules | 9 | 1 | 55 | off | 1.0 | 0.994 (0.994) |  |
| Dahalo | [dal.py](dal.py) | dal | rules | 9 | 0 | 17 | off | 0.909 |  |  |
| Dakota | [dak.py](dak.py) | dak | rules | 28 | 4 | 137 | suffix | 0.945 |  |  |
| Dalmatian | [dlm.py](dlm.py) | dlm | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Dameli | [dml.py](dml.py) | dml | rules | 24 | 14 | 46 | off | 1.0 |  |  |
| Dandami Maria | [daq.py](daq.py) | daq | rules | 14 | 5 | 69 | off | 0.769 |  |  |
| Dangaleat | [daa.py](daa.py) | daa | rules | 48 | 6 | 27 | off | 0.766 |  |  |
| Danish | [dan.py](dan.py) | dan | rules | 229 | 49 | 143 | off | 0.984 | 0.709 (0.666) |  |
| Dar Daju Daju | [djc.py](djc.py) | djc | rules | 5 | 0 | 21 | off | 1.0 |  |  |
| Darai | [dry.py](dry.py) | dry | rules | 7 | 5 | 30 | off | 0.762 |  |  |
| Darfur Arabic | [apd.py](apd.py) | apd | rules | 32 | 6 | 177 | off | 1.0 |  |  |
| Dari | [prs.py](prs.py) | prs | rules | 14 | 3 | 13 | off | 0.682 |  |  |
| Darma | [drd.py](drd.py) | drd | rules | 11 | 8 | 27 | suffix |  |  |  |
| Daw | [kwa.py](kwa.py) | kwa | rules | 3 | 0 | 0 | off | 1.0 |  |  |
| Dazaga | [dzg.py](dzg.py) | dzg | rules | 19 | 0 | 46 | off | 0.571 |  |  |
| Dela | [row.py](row.py) | row | rules | 13 | 0 | 34 | off | 1.0 |  |  |
| Demotic Egyptian | [dem.py](dem.py) | dem | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Deni | [dny.py](dny.py) | dny | rules | 20 | 3 | 14 | suffix | 1.0 |  |  |
| Denya | [anv.py](anv.py) | anv | rules | 16 | 0 | 30 | off | 1.0 |  |  |
| Dhao | [nfa.py](nfa.py) | nfa | rules | 6 | 0 | 14 | off | 1.0 |  |  |
| Dharug | [xdk.py](xdk.py) | xdk | rules | 11 | 3 | 16 | off | 1.0 |  |  |
| Dharumbal | [xgm.py](xgm.py) | xgm | rules | 7 | 4 | 26 | off | 1.0 |  |  |
| Dhimal | [dhi.py](dhi.py) | dhi | rules | 2 | 0 | 16 | off | 1.0 |  |  |
| Dhivehi | [div.py](div.py) | div | rules | 57 | 54 | 132 | suffix | 0.797 |  |  |
| Dholuo | [luo.py](luo.py) | luo | rules | 3 | 0 | 22 | off | 0.958 |  |  |
| Dhuwal | [duj.py](duj.py) | duj | rules | 15 | 5 | 30 | off | 1.0 |  |  |
| Dii | [dur.py](dur.py) | dur | rules | 2 | 0 | 7 | off | 1.0 |  |  |
| Dimasa | [dis.py](dis.py) | dis | rules | 4 | 0 | 41 | off | 0.957 |  |  |
| Dime | [dim.py](dim.py) | dim | rules | 22 | 0 | 34 | off | 0.867 |  |  |
| din | [din.py](din.py) | din | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Diyari | [dif.py](dif.py) | dif | rules | 3 | 0 | 7 | off | 1.0 |  |  |
| Dizi | [mdx.py](mdx.py) | mdx | rules | 28 | 1 | 30 | off | 0.591 |  |  |
| Dogul Dom | [dbg.py](dbg.py) | dbg | rules | 13 | 38 | 94 | suffix | 0.0 |  |  |
| Dom | [doa.py](doa.py) | doa | rules | 16 | 9 | 81 | off | 0.5 |  |  |
| Domari | [rmt.py](rmt.py) | rmt | rules | 35 | 26 | 419 | suffix | 0.912 |  |  |
| Dompo | [doy.py](doy.py) | doy | rules | 5 | 0 | 10 | off | 1.0 |  |  |
| Dongxiang | [sce.py](sce.py) | sce | rules | 5 | 0 | 3 | off | 1.0 | 0.963 (0.981) |  |
| Doromu-Koki | [kqc.py](kqc.py) | kqc | rules | 11 | 1 | 18 | off | 1.0 |  |  |
| Duala | [dua.py](dua.py) | dua | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Duhumbi | [cvg.py](cvg.py) | cvg | rules | 12 | 2 | 23 | off | 1.0 |  |  |
| Duna | [duc.py](duc.py) | duc | rules | 6 | 0 | 10 | off | 0.737 |  |  |
| Durorp | [krp.py](krp.py) | krp | rules | 7 | 0 | 7 | off | 1.0 |  |  |
| Dutch | [nld.py](nld.py) | nld | rules | 161 | 34 | 216 | off | 0.973 | 0.748 (0.745) |  |
| Duungidjawu | [wkw.py](wkw.py) | wkw | rules | 16 | 10 | 19 | off | 1.0 |  |  |
| Dyaabugay | [dyy.py](dyy.py) | dyy | rules | 5 | 0 | 4 | off | 1.0 |  |  |
| Dyirbal | [dbl.py](dbl.py) | dbl | rules | 13 | 4 | 22 | off | 1.0 |  |  |
| Dzongkha | [dzo.py](dzo.py) | dzo | rules | 16 | 0 | 11 | off | 1.0 |  |  |
| East Uvean | [wls.py](wls.py) | wls | rules | 15 | 0 | 2 | off | 1.0 |  |  |
| East-Central Tangkhul Naga | [nmf.py](nmf.py) | nmf | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Eastern Highland Chatino | [cly.py](cly.py) | cly | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Eastern Hindi | [hne.py](hne.py) | hne | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Eastern Huasteca Nahuatl | [nhe.py](nhe.py) | nhe | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Eastern Lawa | [lwl.py](lwl.py) | lwl | rules | 4 | 0 | 0 | off | 1.0 |  |  |
| Eastern Low German | [nds.py](nds.py) | nds | seeds | 8 | 2 | 1 | off |  |  | 0.0 |
| Eastern Tamang | [taj.py](taj.py) | taj | rules | 6 | 1 | 1 | off | 1.0 |  |  |
| Eastern Tawbuid | [bnj.py](bnj.py) | bnj | rules | 5 | 0 | 10 | off | 1.0 |  |  |
| Ebira | [igb.py](igb.py) | igb | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Edolo | [etr.py](etr.py) | etr | rules | 30 | 12 | 72 | off | 1.0 |  |  |
| Egyptian (Ancient) | [egy.py](egy.py) | egy | rules | 7 | 3 | 5 | off | 1.0 | 0.879 (0.88) |  |
| Egyptian Arabic | [arz.py](arz.py) | arz | rules | 77 | 7 | 57 | off | 0.758 |  |  |
| Eibela | [ail.py](ail.py) | ail | rules | 21 | 3 | 33 | off | 0.976 |  |  |
| Eipo | [eip.py](eip.py) | eip | rules | 6 | 1 | 9 | off | 1.0 |  |  |
| Ejagham | [etu.py](etu.py) | etu | rules | 1 | 0 | 4 | off |  |  |  |
| eko | [eko.py](eko.py) | eko | rules | 2 | 0 | 29 | off | 1.0 |  |  |
| El Nayar Cora | [crn.py](crn.py) | crn | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Elamite | [elx.py](elx.py) | elx | rules | 14 | 0 | 40 | off | 0.769 |  |  |
| Emiliano | [egl.py](egl.py) | egl | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Emirati Arabic | [afb.py](afb.py) | afb | rules | 148 | 20 | 88 | suffix | 0.849 |  |  |
| Ems-Weser Frisian | [stq.py](stq.py) | stq | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Enggano | [eno.py](eno.py) | eno | rules | 14 | 0 | 16 | off | 1.0 |  |  |
| English | [eng.py](eng.py) | eng | rules | 156 | 38 | 93 | suffix | 0.951 | 0.859 (0.844) |  |
| Enindhilyakwa | [aoi.py](aoi.py) | aoi | rules | 33 | 4 | 31 | off | 0.897 |  |  |
| Erromangan | [erg.py](erg.py) | erg | rules | 36 | 8 | 78 | off | 1.0 |  |  |
| Erzya (Serkali dialect) | [myv.py](myv.py) | myv | rules | 42 | 69 | 114 | off | 0.779 | 0.415 (0.415) |  |
| Ese Ejja (ese) | [ese.py](ese.py) | ese | rules | 2 | 0 | 8 | off | 1.0 |  |  |
| Esperanto | [epo.py](epo.py) | epo | rules | 10 | 3 | 3 | off | 0.857 | 0.617 (0.631) |  |
| est | [est.py](est.py) | est | seeds | 8 | 1 | 2 | off |  |  | 0.0 |
| Eton | [eto.py](eto.py) | eto | rules | 2 | 0 | 14 | off |  |  |  |
| Etruscan | [ett.py](ett.py) | ett | rules | 23 | 5 | 26 | off | 0.96 |  |  |
| Eudeve | [eud.py](eud.py) | eud | rules | 23 | 3 | 68 | off | 0.955 |  |  |
| Even | [eve.py](eve.py) | eve | rules | 12 | 3 | 96 | off | 1.0 | 0.971 (0.971) |  |
| Evenki | [evn.py](evn.py) | evn | rules | 24 | 12 | 241 | off | 0.968 | 0.396 (0.396) |  |
| Ewe | [ewe.py](ewe.py) | ewe | rules | 5 | 0 | 12 | off | 0.792 |  |  |
| Ewondo | [ewo.py](ewo.py) | ewo | rules | 107 | 8 | 86 | off | 0.618 |  |  |
| Extremaduran | [ext.py](ext.py) | ext | rules | 5 | 3 | 25 | off | 1.0 |  |  |
| Eyak | [eya.py](eya.py) | eya | rules | 9 | 0 | 19 | off | 1.0 |  |  |
| Faifi | [fif.py](fif.py) | fif | rules | 16 | 0 | 80 | off | 0.789 |  |  |
| Fala | [fax.py](fax.py) | fax | seeds | 8 | 1 | 2 | off |  |  | 0.0 |
| fam | [fam.py](fam.py) | fam | rules | 2 | 0 | 12 | off | 1.0 |  |  |
| Fang | [fan.py](fan.py) | fan | rules | 34 | 0 | 61 | off | 0.88 |  |  |
| Farefare | [gur.py](gur.py) | gur | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Faroese | [fao.py](fao.py) | fao | rules | 12 | 0 | 21 | off | 0.911 | 0.0 (0.0) |  |
| Fiji Hindi | [hif.py](hif.py) | hif | rules | 23 | 6 | 26 | off | 0.929 |  |  |
| Fijian | [fij.py](fij.py) | fij | rules | 6 | 0 | 17 | off | 0.913 |  |  |
| Filipino | [fil.py](fil.py) | fil | rules | 176 | 0 | 534 | off | 0.883 |  |  |
| Filomeno Mata Totonac | [tlp.py](tlp.py) | tlp | rules | 13 | 1 | 13 | suffix | 1.0 |  |  |
| Finnish | [fin.py](fin.py) | fin | rules | 105 | 318 | 225 | off | 1.0 | 0.464 (0.382) |  |
| Fon | [fon.py](fon.py) | fon | rules | 6 | 0 | 4 | off | 0.75 |  |  |
| French | [fra.py](fra.py) | fra | rules | 123 | 257 | 759 | suffix | 0.963 | 0.386 (0.498) |  |
| French (Acadian dialect) | [fra_acadian.py](fra_acadian.py) |  | rules | 9 | 2 | 52 | off | 1.0 |  |  |
| Frisian | [fir.py](fir.py) | fir | rules | 13 | 4 | 41 | off | 0.98 |  |  |
| Friulian | [fur.py](fur.py) | fur | seeds | 8 | 2 | 0 | off |  |  | 0.0 |
| frm | [frm.py](frm.py) | frm | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Fulniô | [fun.py](fun.py) | fun | rules | 15 | 14 | 29 | off | 0.935 |  |  |
| Futuna-Aniwa | [fut.py](fut.py) | fut | rules | 15 | 1 | 36 | off | 0.978 |  |  |
| Fuyug | [fuy.py](fuy.py) | fuy | rules | 1 | 0 | 8 | off | 1.0 |  |  |
| Fwe | [fwe.py](fwe.py) | fwe | rules | 16 | 0 | 22 | off |  |  |  |
| Ga | [gaa.py](gaa.py) | gaa | rules | 14 | 2 | 5 | off | 1.0 |  |  |
| Gaagudju | [gbu.py](gbu.py) | gbu | rules | 16 | 1 | 36 | off | 0.9 |  |  |
| Gadaba | [gbj.py](gbj.py) | gbj | rules | 1 | 0 | 1 | off | 1.0 |  |  |
| Gagauz | [gag.py](gag.py) | gag | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Galician | [glg.py](glg.py) | glg | rules | 36 | 104 | 347 | suffix | 0.957 | 0.617 (0.654) |  |
| Gallurese Sardinian | [sdn.py](sdn.py) | sdn | seeds | 8 | 2 | 2 | off |  |  | 0.0 |
| Galo | [adl.py](adl.py) | adl | rules | 1 | 0 | 0 | off | 1.0 |  |  |
| Galoli-Talur | [gal.py](gal.py) | gal | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Gamilaraay | [kld.py](kld.py) | kld | rules | 47 | 23 | 79 | suffix | 0.86 |  |  |
| Garhwali | [gbm.py](gbm.py) | gbm | rules | 1 | 0 | 19 | off | 1.0 |  |  |
| Garifuna | [cab.py](cab.py) | cab | rules | 12 | 2 | 6 | off | 1.0 |  |  |
| Gaulish | [xcg.py](xcg.py) | xcg | rules | 24 | 1 | 176 | off | 0.96 |  |  |
| Gawraǰūyī | [hac.py](hac.py) | hac | rules | 12 | 5 | 69 | off | 0.988 | 0.286 (0.286) |  |
| Gayo | [gay.py](gay.py) | gay | rules | 11 | 0 | 0 | off | 1.0 |  |  |
| Gbari | [gby.py](gby.py) | gby | rules | 4 | 0 | 2 | off | 1.0 |  |  |
| Ge'ez | [gez.py](gez.py) | gez | rules | 29 | 6 | 69 | off | 0.808 |  |  |
| Geba Karen | [kvq.py](kvq.py) | kvq | rules | 1 | 0 | 4 | off | 1.0 |  |  |
| Gedeo | [drs.py](drs.py) | drs | rules | 20 | 8 | 29 | off | 0.938 | 0.963 (0.968) |  |
| Gemzek | [gnd.py](gnd.py) | gnd | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Georgian | [kat.py](kat.py) | kat | rules | 185 | 86 | 1442 | off | 0.835 |  |  |
| German | [deu.py](deu.py) | deu | rules | 173 | 39 | 253 | suffix-keep-lemma-endings | 0.85 | 0.843 (0.657) |  |
| Gheg Albanian | [aln.py](aln.py) | aln | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ghomara Berber | [gho.py](gho.py) | gho | rules | 201 | 14 | 272 | suffix-keep-lemma-endings | 1.0 |  |  |
| Ghulfan | [ghl.py](ghl.py) | ghl | rules | 2 | 7 | 21 | off | 1.0 |  |  |
| Gilit Mesopotamian Arabic | [acm.py](acm.py) | acm | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Girirra | [gii.py](gii.py) | gii | rules | 59 | 17 | 117 | suffix | 0.992 |  |  |
| Gitksan | [git.py](git.py) | git | rules | 22 | 1 | 25 | off | 0.976 |  |  |
| Godoberi | [gdo.py](gdo.py) | gdo | rules | 11 | 2 | 71 | off | 0.913 |  |  |
| Goemai | [ank.py](ank.py) | ank | rules | 11 | 0 | 11 | off | 1.0 |  |  |
| Gofa | [gof.py](gof.py) | gof | rules | 9 | 0 | 33 | off | 0.938 |  |  |
| Golin | [gvf.py](gvf.py) | gvf | rules | 24 | 3 | 14 | suffix | 1.0 |  |  |
| Gonja | [gjn.py](gjn.py) | gjn | rules | 4 | 0 | 15 | off | 0.607 |  |  |
| Gooniyandi | [gni.py](gni.py) | gni | rules | 3 | 0 | 16 | off | 1.0 |  |  |
| Gorontalo | [gor.py](gor.py) | gor | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Gothic | [got.py](got.py) | got | rules | 85 | 56 | 459 | off | 0.934 | 0.533 (0.396) |  |
| Gourmanchéma | [gux.py](gux.py) | gux | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Guajajara | [gub.py](gub.py) | gub | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Guarani (Paraguayan) | [gug.py](gug.py) | gug | rules | 16 | 0 | 35 | off | 0.87 | 0.477 (0.442) |  |
| Guaraní | [gnw.py](gnw.py) | gnw | rules | 19 | 0 | 60 | off | 1.0 |  |  |
| Guayabero | [guo.py](guo.py) | guo | rules | 24 | 23 | 34 | off | 0.886 |  |  |
| Guaymi | [gym.py](gym.py) | gym | rules | 12 | 3 | 12 | off | 0.978 |  |  |
| Guhu Samane | [ghs.py](ghs.py) | ghs | rules | 6 | 0 | 12 | off | 1.0 |  |  |
| Guinea-Bissau Creole | [pov.py](pov.py) | pov | rules | 6 | 0 | 12 | off | 0.957 |  |  |
| Gujarati | [guj.py](guj.py) | guj | rules | 16 | 5 | 67 | off | 0.953 | 0.615 (0.615) |  |
| Gumuz | [guk.py](guk.py) | guk | rules | 104 | 14 | 78 | off | 0.77 |  |  |
| Gurindji | [gue.py](gue.py) | gue | rules | 22 | 16 | 27 | off | 0.813 |  |  |
| Gurr-goni | [gge.py](gge.py) | gge | rules | 14 | 0 | 17 | off | 0.765 |  |  |
| Gurung | [gvr.py](gvr.py) | gvr | rules | 13 | 3 | 6 | off | 1.0 |  |  |
| Guugu Yimidhirr | [kky.py](kky.py) | kky | rules | 18 | 3 | 40 | off | 1.0 |  |  |
| Guìqióng | [gqi.py](gqi.py) | gqi | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Gwama | [kmq.py](kmq.py) | kmq | rules | 9 | 0 | 75 | off | 1.0 |  |  |
| Gwich'in | [gwi.py](gwi.py) | gwi | rules | 41 | 6 | 624 | off | 0.979 | 0.576 (0.576) |  |
| Gyeli | [gyi.py](gyi.py) | gyi | rules | 7 | 0 | 28 | off | 1.0 |  |  |
| Hadari Arabic | [ayh.py](ayh.py) | ayh | rules | 17 | 1 | 15 | off | 1.0 |  |  |
| Hadiyya | [hdy.py](hdy.py) | hdy | rules | 9 | 0 | 29 | off | 0.826 |  |  |
| Hadza | [hts.py](hts.py) | hts | rules | 3 | 3 | 7 | off | 1.0 |  |  |
| hai | [hai.py](hai.py) | hai | seeds | 8 | 1 | 0 | off |  |  |  |
| Haida | [hax.py](hax.py) | hax | rules | 24 | 0 | 26 | off | 0.367 |  |  |
| Haitian Creole | [hat.py](hat.py) | hat | rules | 4 | 0 | 0 | off | 1.0 | 0.884 (0.884) |  |
| Hakhun Tangsa | [njb.py](njb.py) | njb | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Halkomelem | [hur.py](hur.py) | hur | rules | 9 | 0 | 7 | off | 1.0 |  |  |
| Hamer-Banna | [amf.py](amf.py) | amf | seeds | 8 | 1 | 2 | off |  |  | 0.0 |
| Hanga Hundi | [wos.py](wos.py) | wos | rules | 3 | 0 | 8 | off | 1.0 |  |  |
| Harari | [har.py](har.py) | har | rules | 138 | 3 | 142 | suffix | 0.408 |  |  |
| Haro | [kcx.py](kcx.py) | kcx | rules | 42 | 11 | 104 | off | 0.973 |  |  |
| Hattic | [xht.py](xht.py) | xht | rules | 14 | 3 | 26 | off | 1.0 |  |  |
| Hausa | [hau.py](hau.py) | hau | rules | 183 | 18 | 196 | off | 0.968 | 0.561 (0.578) |  |
| Hawaiian | [haw.py](haw.py) | haw | rules | 2 | 0 | 6 | off | 0.833 |  |  |
| Haya | [hay.py](hay.py) | hay | rules | 1 | 0 | 12 | off |  |  |  |
| Hdi | [xed.py](xed.py) | xed | rules | 2 | 0 | 10 | off | 1.0 |  |  |
| Hebrew | [hbo.py](hbo.py) | hbo | rules | 4 | 0 | 6 | off |  | 0.159 (0.159) |  |
| Herero | [her.py](her.py) | her | rules | 10 | 0 | 29 | off | 0.875 |  |  |
| Hertevin | [hrt.py](hrt.py) | hrt | rules | 4 | 0 | 14 | off | 1.0 |  |  |
| Hidatsa | [hid.py](hid.py) | hid | rules | 214 | 5 | 343 | off | 0.898 |  |  |
| Hieroglyphic Luwian | [hlu.py](hlu.py) | hlu | rules | 21 | 11 | 26 | suffix | 0.977 |  |  |
| Highland Puebla Nahuatl | [azz.py](azz.py) | azz | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Hijazi Arabic | [acw.py](acw.py) | acw | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Hiligaynon | [hil.py](hil.py) | hil | rules | 24 | 0 | 29 | off | 1.0 |  |  |
| Hindi | [hin.py](hin.py) | hin | rules | 6 | 2 | 9 | off | 1.0 |  |  |
| Hindustani | [hns.py](hns.py) | hns | rules | 16 | 0 | 35 | off | 1.0 |  |  |
| Hinuq | [gin.py](gin.py) | gin | rules | 57 | 36 | 128 | suffix | 0.937 |  |  |
| Hittite | [hit.py](hit.py) | hit | rules | 254 | 229 | 644 | suffix-keep-lemma-endings | 0.946 | 0.489 (0.489) |  |
| Hkongso | [anl.py](anl.py) | anl | rules | 3 | 0 | 4 | off |  |  |  |
| Hmong Noir | [hmv.py](hmv.py) | hmv | rules | 4 | 0 | 3 | off | 1.0 |  |  |
| Ho | [hoc.py](hoc.py) | hoc | rules | 16 | 6 | 56 | off | 0.838 |  |  |
| Hoava | [hoa.py](hoa.py) | hoa | rules | 9 | 7 | 16 | off | 1.0 |  |  |
| Hobyot | [hoh.py](hoh.py) | hoh | rules | 65 | 10 | 140 | suffix | 0.872 |  |  |
| Hokkaido Ainu | [ain.py](ain.py) | ain | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Hopi | [hop.py](hop.py) | hop | rules | 74 | 1 | 65 | off | 0.931 |  |  |
| Hozo | [hoz.py](hoz.py) | hoz | rules | 2 | 0 | 1 | off | 1.0 |  |  |
| Hrusso Aka | [hru.py](hru.py) | hru | rules | 5 | 0 | 13 | off | 1.0 |  |  |
| hsi | [hsi.py](hsi.py) | hsi | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Huarong | [hsn.py](hsn.py) | hsn | rules | 2 | 0 | 4 | off | 1.0 |  |  |
| Huastec | [hus.py](hus.py) | hus | rules | 2 | 0 | 15 | off | 1.0 |  |  |
| Huehuetla Tepehua | [tee.py](tee.py) | tee | rules | 5 | 2 | 18 | off | 1.0 |  |  |
| Huichol | [hch.py](hch.py) | hch | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Hungarian | [hun.py](hun.py) | hun | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Hunsrik | [hrx.py](hrx.py) | hrx | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Hup | [jup.py](jup.py) | jup | rules | 2 | 0 | 9 | off |  |  |  |
| Hupa | [hup.py](hup.py) | hup | rules | 10 | 0 | 34 | off | 0.878 |  |  |
| Hurrian | [xhu.py](xhu.py) | xhu | rules | 7 | 0 | 9 | off | 1.0 |  |  |
| I'saka | [ksi.py](ksi.py) | ksi | rules | 9 | 0 | 58 | off | 0.941 |  |  |
| Iaai | [iai.py](iai.py) | iai | rules | 3 | 9 | 2 | off | 1.0 |  |  |
| Iban | [iba.py](iba.py) | iba | rules | 1 | 0 | 1 | off |  |  |  |
| Ibanag | [ibg.py](ibg.py) | ibg | rules | 11 | 0 | 59 | off | 0.71 |  |  |
| Ibibio | [ibb.py](ibb.py) | ibb | rules | 32 | 0 | 40 | off | 0.895 |  |  |
| Icelandic | [isl.py](isl.py) | isl | rules | 76 | 64 | 413 | off | 0.968 | 0.59 (0.562) |  |
| Ida'an | [dbj.py](dbj.py) | dbj | rules | 7 | 0 | 5 | off | 1.0 |  |  |
| Ido | [ido.py](ido.py) | ido | rules | 4 | 3 | 0 | off | 1.0 |  |  |
| Idu | [clk.py](clk.py) | clk | rules | 3 | 0 | 7 | off | 1.0 |  |  |
| Igbo | [ibo.py](ibo.py) | ibo | rules | 6 | 0 | 19 | off | 1.0 |  |  |
| Ik | [ikw.py](ikw.py) | ikw | rules | 51 | 18 | 49 | off | 1.0 |  |  |
| Ik | [ikx.py](ikx.py) | ikx | rules | 46 | 20 | 72 | off | 0.873 |  |  |
| ike | [ike.py](ike.py) | ike | seeds | 4 | 3 | 2 | off |  |  | 0.0 |
| Ikizu | [ikz.py](ikz.py) | ikz | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ikota | [koq.py](koq.py) | koq | rules | 9 | 0 | 24 | off | 0.875 |  |  |
| Illirian | [xil.py](xil.py) | xil | rules | 13 | 0 | 97 | off | 0.867 |  |  |
| Illirica (Slavic) | [kjv.py](kjv.py) | kjv | rules | 28 | 24 | 117 | off | 0.92 |  |  |
| ilo | [ilo.py](ilo.py) | ilo | rules | 7 | 0 | 18 | off | 1.0 |  |  |
| Imonda | [imn.py](imn.py) | imn | rules | 2 | 0 | 12 | off | 1.0 |  |  |
| Inari Saami | [smn.py](smn.py) | smn | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Indonesian | [ind.py](ind.py) | ind | rules | 13 | 0 | 1 | off | 0.929 | 0.825 (0.825) |  |
| Ingrian | [izh.py](izh.py) | izh | rules | 37 | 69 | 371 | suffix | 0.966 |  |  |
| Ingush | [inh.py](inh.py) | inh | rules | 118 | 40 | 341 | off | 0.786 |  |  |
| Innamincka | [ynd.py](ynd.py) | ynd | rules | 9 | 2 | 30 | off | 1.0 |  |  |
| Interlingua | [ina.py](ina.py) | ina | rules | 19 | 10 | 21 | suffix | 0.99 |  |  |
| Ionic-Attic Ancient Greek | [grc.py](grc.py) | grc | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Iowa | [iow.py](iow.py) | iow | rules | 1 | 0 | 4 | off | 1.0 |  |  |
| Irabu (Miyako Ryukyuan) | [mvi.py](mvi.py) | mvi | rules | 22 | 13 | 50 | off | 0.776 |  |  |
| Iraqw | [irk.py](irk.py) | irk | rules | 9 | 2 | 13 | off | 0.838 |  |  |
| Irarutu | [irh.py](irh.py) | irh | rules | 3 | 0 | 15 | off | 1.0 |  |  |
| Irish | [gle.py](gle.py) | gle | rules | 47 | 10 | 111 | off | 0.955 | 0.481 (0.48) |  |
| Irish Anglo-Norman | [yol.py](yol.py) | yol | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ishkashimi | [isk.py](isk.py) | isk | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Isoko | [iso.py](iso.py) | iso | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Istriot | [ist.py](ist.py) | ist | seeds | 8 | 3 | 1 | off |  |  | 0.0 |
| Istro-Romanian | [ruo.py](ruo.py) | ruo | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Italian | [ita.py](ita.py) | ita | rules | 67 | 49 | 164 | suffix | 0.986 | 0.597 (0.66) |  |
| Italian (historical stage) | [ita_hist.py](ita_hist.py) |  | rules | 12 | 4 | 69 | off | 0.99 |  |  |
| Italian (Sardinian dialect) | [ita_sardinian.py](ita_sardinian.py) |  | rules | 2 | 3 | 43 | off | 1.0 |  |  |
| Ixil | [ixl.py](ixl.py) | ixl | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Ixtenco Otomi | [otz.py](otz.py) | otz | rules | 1 | 0 | 8 | off | 1.0 |  |  |
| Iyive | [uiv.py](uiv.py) | uiv | rules | 7 | 0 | 4 | off | 0.846 |  |  |
| Iyo | [nca.py](nca.py) | nca | rules | 4 | 1 | 16 | off | 1.0 |  |  |
| Jambi Malay | [jax.py](jax.py) | jax | rules | 1 | 0 | 4 | off | 1.0 |  |  |
| Japanese | [jpn.py](jpn.py) | jpn | rules | 9 | 3 | 8 | off | 1.0 | 1.0 (1.0) |  |
| Jaqaru | [jqr.py](jqr.py) | jqr | rules | 45 | 0 | 6 | off | 1.0 |  |  |
| Jarai | [jra.py](jra.py) | jra | rules | 4 | 0 | 3 | off | 1.0 |  |  |
| Jarawa | [jar.py](jar.py) | jar | rules | 4 | 0 | 4 | off | 0.714 |  |  |
| Jarawara | [jaa.py](jaa.py) | jaa | rules | 15 | 0 | 18 | off | 1.0 | 0.611 (0.611) |  |
| Javanese | [jav.py](jav.py) | jav | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Jejara | [pzn.py](pzn.py) | pzn | rules | 6 | 2 | 3 | off | 0.867 |  |  |
| Jejueo | [jje.py](jje.py) | jje | seeds | 8 | 2 | 3 | off |  |  | 0.0 |
| Jemez Towa | [tow.py](tow.py) | tow | rules | 5 | 0 | 11 | off | 1.0 |  |  |
| Jewish Babylonian Aramaic | [tmr.py](tmr.py) | tmr | rules | 23 | 5 | 102 | off | 0.942 |  |  |
| Jibbali | [shv.py](shv.py) | shv | rules | 24 | 7 | 149 | off | 0.987 |  |  |
| Jingulu | [jig.py](jig.py) | jig | rules | 5 | 0 | 23 | off | 0.967 |  |  |
| Jiwarli | [mem.py](mem.py) | mem | rules | 33 | 6 | 45 | off | 0.88 |  |  |
| Judeo-Italian | [itk.py](itk.py) | itk | seeds | 8 | 2 | 3 | off |  |  | 0.0 |
| Jur Modo | [bex.py](bex.py) | bex | rules | 2 | 0 | 7 | off | 0.714 |  |  |
| Juǀ'hoan | [ktz.py](ktz.py) | ktz | rules | 26 | 4 | 20 | off | 0.957 |  |  |
| K'iche' | [quc.py](quc.py) | quc | rules | 33 | 0 | 135 | off | 0.788 | 0.645 (0.645) |  |
| Kabardian | [kbd.py](kbd.py) | kbd | rules | 23 | 6 | 57 | off | 0.723 |  |  |
| Kabwa | [cwa.py](cwa.py) | cwa | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Kabyle | [kab.py](kab.py) | kab | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Kadiwéu | [kbc.py](kbc.py) | kbc | rules | 7 | 1 | 13 | off | 1.0 | 0.409 (0.414) |  |
| Kagulu | [kki.py](kki.py) | kki | rules | 5 | 0 | 20 | off | 0.957 |  |  |
| Kaiwá | [kgk.py](kgk.py) | kgk | rules | 1 | 0 | 4 | off | 1.0 |  |  |
| Kajtak | [xdq.py](xdq.py) | xdq | seeds | 8 | 0 | 7 | off |  |  | 0.0 |
| Kaki Ae | [tbd.py](tbd.py) | tbd | rules | 21 | 2 | 20 | suffix | 1.0 |  |  |
| Kalamang | [kgv.py](kgv.py) | kgv | rules | 23 | 4 | 32 | suffix | 0.893 |  |  |
| Kalapuya | [kyl.py](kyl.py) | kyl | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Kalaw Kawaw Ya | [mwp.py](mwp.py) | mwp | rules | 18 | 19 | 81 | suffix | 1.0 |  |  |
| Kalinago | [crb.py](crb.py) | crb | rules | 6 | 0 | 3 | off | 1.0 |  |  |
| Kalkatungu | [ktg.py](ktg.py) | ktg | rules | 4 | 3 | 4 | off | 1.0 |  |  |
| Kalmyk | [xal.py](xal.py) | xal | rules | 3 | 1 | 12 | off | 1.0 | 0.574 (0.583) |  |
| Kamano | [kbq.py](kbq.py) | kbq | rules | 1 | 0 | 9 | off | 1.0 |  |  |
| Kamas-Koibal | [xas.py](xas.py) | xas | seeds | 8 | 2 | 3 | off |  |  | 0.0 |
| Kamasau (Wand Tuan) | [kms.py](kms.py) | kms | rules | 17 | 0 | 40 | off | 1.0 |  |  |
| Kamba (Kenya) | [kam.py](kam.py) | kam | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Kambaata | [ktb.py](ktb.py) | ktb | rules | 169 | 92 | 319 | off | 0.946 |  |  |
| Kambera | [xbr.py](xbr.py) | xbr | rules | 11 | 0 | 29 | off | 0.569 |  |  |
| Kamsá | [kbh.py](kbh.py) | kbh | rules | 1 | 0 | 4 | off | 1.0 |  |  |
| Kamu | [xmu.py](xmu.py) | xmu | rules | 2 | 0 | 10 | off | 1.0 |  |  |
| Kamula | [xla.py](xla.py) | xla | rules | 13 | 2 | 25 | off | 1.0 |  |  |
| Kanashi | [xns.py](xns.py) | xns | rules | 27 | 8 | 42 | suffix | 0.964 |  |  |
| Kanasi | [soq.py](soq.py) | soq | rules | 1 | 0 | 1 | off | 1.0 |  |  |
| Kangri | [xnr.py](xnr.py) | xnr | seeds | 8 | 2 | 1 | off |  |  |  |
| Kaninuwa | [wat.py](wat.py) | wat | rules | 3 | 5 | 4 | off | 1.0 |  |  |
| Kanju | [kbe.py](kbe.py) | kbe | rules | 1 | 0 | 4 | off | 1.0 |  |  |
| Kankanaey | [kne.py](kne.py) | kne | rules | 3 | 0 | 0 | off |  |  |  |
| Kannada | [kan.py](kan.py) | kan | rules | 11 | 6 | 25 | off | 0.982 |  |  |
| Kanoê | [kxo.py](kxo.py) | kxo | rules | 2 | 0 | 10 | off | 1.0 |  |  |
| Kaonde | [kqn.py](kqn.py) | kqn | rules | 1 | 0 | 1 | off | 1.0 |  |  |
| Kaqchikel | [cak.py](cak.py) | cak | rules | 39 | 1 | 102 | off | 0.922 |  |  |
| Kara | [leu.py](leu.py) | leu | rules | 3 | 0 | 4 | off | 1.0 |  |  |
| Karachay-Balkar | [krc.py](krc.py) | krc | rules | 7 | 0 | 51 | off | 0.757 |  |  |
| Karajá | [kpj.py](kpj.py) | kpj | rules | 6 | 1 | 7 | off | 1.0 |  |  |
| Karami | [xar.py](xar.py) | xar | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Karamojong | [kdj.py](kdj.py) | kdj | rules | 119 | 0 | 161 | off | 0.875 |  |  |
| Karbi | [gbw.py](gbw.py) | gbw | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Karelian | [krl.py](krl.py) | krl | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Karijona | [cbd.py](cbd.py) | cbd | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Karirí-Xocó | [kzw.py](kzw.py) | kzw | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Karo (Brazil) | [arr.py](arr.py) | arr | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Karo Batak | [btx.py](btx.py) | btx | rules | 9 | 0 | 9 | off | 1.0 |  |  |
| Kashibo-Kakataibo | [cbr.py](cbr.py) | cbr | rules | 10 | 2 | 1 | off | 1.0 |  |  |
| Kashmiri | [kas.py](kas.py) | kas | rules | 93 | 25 | 180 | off | 0.774 | 0.629 (0.629) |  |
| Kaska | [kkz.py](kkz.py) | kkz | rules | 5 | 0 | 56 | off | 1.0 |  |  |
| Katukina | [kav.py](kav.py) | kav | rules | 2 | 0 | 9 | off | 1.0 |  |  |
| Kayabi | [kyz.py](kyz.py) | kyz | rules | 20 | 0 | 43 | off | 0.763 |  |  |
| Kayan Lahta | [pdu.py](pdu.py) | pdu | rules | 3 | 0 | 2 | off | 0.714 |  |  |
| Kayapó | [txu.py](txu.py) | txu | rules | 22 | 1 | 5 | off | 0.6 |  |  |
| Kayardild | [gyd.py](gyd.py) | gyd | rules | 15 | 2 | 32 | off | 1.0 |  |  |
| Kazakh | [kaz.py](kaz.py) | kaz | rules | 13 | 3 | 64 | off | 0.975 | 0.455 (0.455) |  |
| Kelantan-Pattani Malay | [mfa.py](mfa.py) | mfa | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Kera | [ker.py](ker.py) | ker | rules | 4 | 0 | 23 | off | 0.929 |  |  |
| Ket | [ket.py](ket.py) | ket | rules | 48 | 4 | 86 | off | 1.0 |  |  |
| Kewa | [kew.py](kew.py) | kew | rules | 1 | 0 | 7 | off | 1.0 |  |  |
| Khakas | [kjh.py](kjh.py) | kjh | seeds | 8 | 2 | 1 | off |  |  | 0.0 |
| Khalaj Turkic | [klj.py](klj.py) | klj | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Khaling | [klr.py](klr.py) | klr | rules | 5 | 0 | 6 | off | 1.0 |  |  |
| Kham | [kip.py](kip.py) | kip | rules | 1 | 0 | 12 | off |  |  |  |
| Khamnigan Mongol | [ykh.py](ykh.py) | ykh | rules | 2 | 0 | 12 | off | 1.0 |  |  |
| Khanty | [kca.py](kca.py) | kca | rules | 12 | 5 | 38 | off | 1.0 |  |  |
| Kharia | [khr.py](khr.py) | khr | rules | 3 | 0 | 2 | off | 1.0 |  |  |
| Khmer | [kxm.py](kxm.py) | kxm | rules | 7 | 0 | 0 | off | 1.0 |  |  |
| Khmu | [kjg.py](kjg.py) | kjg | rules | 6 | 0 | 4 | off | 1.0 |  |  |
| Khroskyabs | [jiq.py](jiq.py) | jiq | rules | 1 | 0 | 8 | off | 1.0 |  |  |
| Khwarshi | [khv.py](khv.py) | khv | rules | 20 | 19 | 93 | off | 1.0 |  |  |
| Kibiri | [prm.py](prm.py) | prm | rules | 48 | 42 | 168 | suffix | 0.906 |  |  |
| Kickapoo | [kic.py](kic.py) | kic | rules | 15 | 5 | 23 | off | 0.975 |  |  |
| Kikongo (Kisolongo dialect) | [kng.py](kng.py) | kng | rules | 29 | 0 | 174 | off | 0.931 |  |  |
| Kikuyu | [kik.py](kik.py) | kik | rules | 3 | 0 | 47 | off | 1.0 |  |  |
| Kildin Sami | [sjd.py](sjd.py) | sjd | rules | 28 | 19 | 125 | off | 1.0 |  |  |
| Kilikisch-Armenisch | [xcl.py](xcl.py) | xcl | rules | 21 | 9 | 91 | off | 1.0 | 0.569 (0.569) |  |
| Kilivila | [kij.py](kij.py) | kij | rules | 1 | 0 | 7 | off | 1.0 |  |  |
| Kimbundu | [kmb.py](kmb.py) | kmb | rules | 15 | 0 | 41 | off | 1.0 |  |  |
| Kinyarwanda | [kin.py](kin.py) | kin | rules | 9 | 0 | 29 | off | 1.0 |  |  |
| Kiowa | [kio.py](kio.py) | kio | rules | 17 | 3 | 29 | off | 1.0 |  |  |
| Kipchak Turkish (Armenian script) | [crh.py](crh.py) | crh | rules | 22 | 20 | 142 | suffix | 0.904 |  |  |
| Kipchak Urum | [uum.py](uum.py) | uum | seeds | 8 | 2 | 1 | off |  |  | 0.0 |
| Kirghiz | [kir.py](kir.py) | kir | seeds | 8 | 2 | 2 | off |  |  | 0.0 |
| Kiribati (Gilbertese) | [gil.py](gil.py) | gil | rules | 20 | 8 | 27 | off | 1.0 |  |  |
| Kisi | [kiz.py](kiz.py) | kiz | rules | 19 | 3 | 26 | off | 0.831 |  |  |
| Kitanemuk | [ser.py](ser.py) | ser | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Klamath | [kla.py](kla.py) | kla | rules | 3 | 0 | 11 | off | 1.0 |  |  |
| Kman | [mxj.py](mxj.py) | mxj | rules | 6 | 0 | 18 | off | 1.0 |  |  |
| Koasati | [cku.py](cku.py) | cku | rules | 2 | 0 | 15 | off | 1.0 |  |  |
| Koch (Harigaya) | [kdq.py](kdq.py) | kdq | rules | 5 | 0 | 8 | off | 0.688 |  |  |
| Kodi | [kod.py](kod.py) | kod | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Kohistani Shina | [plk.py](plk.py) | plk | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Koireng | [nkd.py](nkd.py) | nkd | rules | 12 | 1 | 7 | off | 0.84 |  |  |
| kok | [kok.py](kok.py) | kok | seeds | 8 | 0 | 8 | off |  |  |  |
| Kokama-Kokamilla | [cod.py](cod.py) | cod | rules | 10 | 0 | 5 | off | 0.867 |  |  |
| Kokota | [kkk.py](kkk.py) | kkk | rules | 6 | 0 | 16 | off | 1.0 |  |  |
| Kol | [kol.py](kol.py) | kol | rules | 2 | 0 | 8 | off | 0.692 |  |  |
| Koluwawa | [klx.py](klx.py) | klx | rules | 8 | 0 | 20 | off | 1.0 |  |  |
| Kombai | [tyn.py](tyn.py) | tyn | rules | 2 | 0 | 11 | off | 1.0 |  |  |
| Kombio | [xbi.py](xbi.py) | xbi | rules | 1 | 0 | 11 | off | 1.0 |  |  |
| Komi | [kpv.py](kpv.py) | kpv | rules | 6 | 22 | 34 | off | 0.989 | 0.493 (0.483) |  |
| Komi-Permyak | [koi.py](koi.py) | koi | rules | 5 | 0 | 46 | off | 1.0 | 0.538 (0.538) |  |
| Komnzo | [kmm.py](kmm.py) | kmm | rules | 3 | 12 | 23 | off | 1.0 |  |  |
| Konai | [kxw.py](kxw.py) | kxw | rules | 47 | 19 | 36 | suffix | 0.97 |  |  |
| Konkomba | [xon.py](xon.py) | xon | rules | 51 | 3 | 52 | suffix | 0.922 |  |  |
| Konso | [kxc.py](kxc.py) | kxc | rules | 4 | 0 | 15 | off | 1.0 |  |  |
| Kopar | [xop.py](xop.py) | xop | rules | 8 | 1 | 13 | off | 1.0 |  |  |
| Korafe | [kpr.py](kpr.py) | kpr | rules | 37 | 18 | 61 | suffix | 0.794 |  |  |
| Korean | [kor.py](kor.py) | kor | rules | 15 | 1 | 44 | off | 0.933 | 0.316 (0.316) |  |
| Koromfe | [kfz.py](kfz.py) | kfz | rules | 79 | 11 | 65 | off | 0.871 |  |  |
| Koromu | [xes.py](xes.py) | xes | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Kosraean | [kos.py](kos.py) | kos | rules | 6 | 0 | 0 | off | 1.0 |  |  |
| Kotava | [avk.py](avk.py) | avk | rules | 24 | 6 | 30 | off | 0.886 |  |  |
| Kott | [zko.py](zko.py) | zko | rules | 38 | 9 | 127 | off | 0.889 |  |  |
| Koyi Rai | [kkt.py](kkt.py) | kkt | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Krimchak | [jct.py](jct.py) | jct | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Kriol | [rop.py](rop.py) | rop | rules | 5 | 0 | 7 | off | 0.8 |  |  |
| Kristang (Malacca Creole Portuguese) | [mcm.py](mcm.py) | mcm | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Kryts | [kry.py](kry.py) | kry | rules | 5 | 0 | 63 | off | 1.0 |  |  |
| Kua'nsi | [ykn.py](ykn.py) | ykn | rules | 7 | 1 | 1 | off | 0.714 |  |  |
| Kuche | [ruk.py](ruk.py) | ruk | rules | 86 | 83 | 223 | suffix | 0.947 |  |  |
| Kui | [kvd.py](kvd.py) | kvd | rules | 16 | 2 | 78 | off | 0.582 |  |  |
| Kuku Yalanji | [gvn.py](gvn.py) | gvn | rules | 2 | 0 | 9 | off | 1.0 |  |  |
| Kulina | [cul.py](cul.py) | cul | rules | 19 | 0 | 56 | off | 0.659 |  |  |
| Kuman | [kue.py](kue.py) | kue | rules | 14 | 4 | 139 | off | 0.894 |  |  |
| Kumyk | [kum.py](kum.py) | kum | seeds | 8 | 2 | 0 | off |  |  | 0.0 |
| Kunbarlang | [wlg.py](wlg.py) | wlg | rules | 17 | 5 | 33 | off | 0.958 |  |  |
| Kuot | [kto.py](kto.py) | kto | rules | 185 | 23 | 60 | suffix | 0.978 |  |  |
| Kurrama | [vku.py](vku.py) | vku | rules | 4 | 0 | 15 | off | 1.0 |  |  |
| Kurtöp | [xkz.py](xkz.py) | xkz | rules | 11 | 3 | 12 | off | 0.636 |  |  |
| Kurukh | [kru.py](kru.py) | kru | rules | 48 | 26 | 121 | off | 0.967 |  |  |
| Kusaal | [kus.py](kus.py) | kus | rules | 153 | 31 | 67 | suffix | 0.983 |  |  |
| Kusunda | [kgg.py](kgg.py) | kgg | rules | 37 | 9 | 92 | suffix | 0.81 |  |  |
| Kuteb | [kub.py](kub.py) | kub | rules | 5 | 0 | 11 | off | 0.722 |  |  |
| Kutenai | [kut.py](kut.py) | kut | rules | 10 | 0 | 62 | off | 1.0 |  |  |
| Kuuk Thaayorre | [thd.py](thd.py) | thd | rules | 53 | 23 | 75 | off | 0.974 |  |  |
| Kuvi | [kxv.py](kxv.py) | kxv | rules | 74 | 43 | 131 | off | 0.793 |  |  |
| Kven | [khf.py](khf.py) | khf | rules | 20 | 24 | 65 | off | 1.0 |  |  |
| Kven Finnish | [fkv.py](fkv.py) | fkv | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Kwakum | [kwu.py](kwu.py) | kwu | rules | 5 | 0 | 7 | off | 1.0 |  |  |
| Kwamera | [tnk.py](tnk.py) | tnk | rules | 5 | 0 | 30 | off | 1.0 |  |  |
| Kwanyama | [kua.py](kua.py) | kua | rules | 12 | 1 | 4 | off | 1.0 |  |  |
| Kwara'ae | [kwf.py](kwf.py) | kwf | rules | 3 | 0 | 3 | off | 1.0 |  |  |
| Kwaza | [xwa.py](xwa.py) | xwa | rules | 1 | 0 | 4 | off | 1.0 |  |  |
| Kwomtari | [kwo.py](kwo.py) | kwo | rules | 26 | 4 | 13 | off | 1.0 |  |  |
| Kwényï | [kdk.py](kdk.py) | kdk | rules | 3 | 0 | 9 | off | 1.0 |  |  |
| Ladin | [lld.py](lld.py) | lld | rules | 43 | 85 | 353 | suffix | 0.994 |  |  |
| Ladino | [lad.py](lad.py) | lad | rules | 38 | 81 | 220 | suffix | 0.962 |  |  |
| Laguna Keres | [kjq.py](kjq.py) | kjq | rules | 14 | 0 | 34 | off | 0.686 |  |  |
| Lak | [lbe.py](lbe.py) | lbe | rules | 1 | 0 | 9 | off | 1.0 |  |  |
| Laki (Harsin) | [lki.py](lki.py) | lki | rules | 9 | 16 | 159 | off | 0.806 |  |  |
| Lakota | [lkt.py](lkt.py) | lkt | rules | 43 | 1 | 113 | off | 0.685 |  |  |
| Lamaholot | [slp.py](slp.py) | slp | rules | 14 | 12 | 34 | off | 0.97 |  |  |
| Langi | [lag.py](lag.py) | lag | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Lango | [did.py](did.py) | did | rules | 55 | 8 | 128 | off | 0.835 |  |  |
| Latin | [lat.py](lat.py) | lat | rules | 96 | 18 | 69 | suffix | 0.864 | 0.364 (0.368) |  |
| Latvian | [lav.py](lav.py) | lav | rules | 73 | 56 | 277 | off | 0.952 | 0.504 (0.459) |  |
| Lavukaleve | [lvk.py](lvk.py) | lvk | rules | 154 | 25 | 52 | suffix | 0.967 |  |  |
| Laz | [lzz.py](lzz.py) | lzz | rules | 14 | 15 | 78 | off | 1.0 | 0.436 (0.436) |  |
| Lelemi | [lef.py](lef.py) | lef | rules | 10 | 0 | 22 | off | 1.0 |  |  |
| Lelepa | [lpa.py](lpa.py) | lpa | rules | 4 | 0 | 0 | off | 1.0 |  |  |
| Lembama (Okondja) | [mdt.py](mdt.py) | mdt | rules | 2 | 0 | 9 | off | 1.0 |  |  |
| Lembena | [leq.py](leq.py) | leq | rules | 4 | 0 | 66 | off | 1.0 |  |  |
| Lenakel | [tnl.py](tnl.py) | tnl | rules | 1 | 0 | 8 | off | 1.0 |  |  |
| Lengo | [lgr.py](lgr.py) | lgr | rules | 7 | 0 | 0 | off | 1.0 |  |  |
| Lepcha | [lep.py](lep.py) | lep | rules | 22 | 3 | 33 | off | 0.967 |  |  |
| Levantine Arabic | [apc.py](apc.py) | apc | rules | 25 | 6 | 10 | suffix | 1.0 |  |  |
| Lewo | [lww.py](lww.py) | lww | rules | 4 | 6 | 7 | off | 1.0 |  |  |
| Lezgian | [lez.py](lez.py) | lez | rules | 60 | 17 | 126 | off | 1.0 |  |  |
| Lha'alua | [sxr.py](sxr.py) | sxr | rules | 22 | 2 | 19 | off | 1.0 |  |  |
| Lhomi | [lhm.py](lhm.py) | lhm | rules | 29 | 20 | 9 | suffix | 1.0 |  |  |
| Libyan Arabic | [ayl.py](ayl.py) | ayl | rules | 2 | 0 | 5 | off | 1.0 |  |  |
| Liko | [lik.py](lik.py) | lik | rules | 13 | 0 | 168 | off | 0.737 |  |  |
| Lillooet | [lil.py](lil.py) | lil | rules | 13 | 3 | 65 | off | 0.913 |  |  |
| Limbu | [lif.py](lif.py) | lif | rules | 47 | 42 | 138 | suffix | 0.882 |  |  |
| Limilngan | [lmc.py](lmc.py) | lmc | rules | 22 | 12 | 24 | off | 0.92 |  |  |
| Limos Kalinga | [kmk.py](kmk.py) | kmk | rules | 13 | 0 | 19 | off | 1.0 |  |  |
| Limousin | [lms.py](lms.py) | lms | rules | 14 | 2 | 26 | off | 0.947 |  |  |
| Lingala | [lin.py](lin.py) | lin | rules | 3 | 0 | 14 | off | 1.0 |  |  |
| Linngithigh | [lnj.py](lnj.py) | lnj | seeds | 8 | 2 | 1 | off |  |  | 0.0 |
| Lishana Deni | [lsd.py](lsd.py) | lsd | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Lisu | [lis.py](lis.py) | lis | rules | 2 | 0 | 2 | off | 1.0 |  |  |
| Lithuanian | [lit.py](lit.py) | lit | rules | 73 | 96 | 265 | off | 0.997 | 0.352 (0.354) |  |
| Liv | [liv.py](liv.py) | liv | seeds | 8 | 2 | 3 | off |  |  | 0.0 |
| Livvi | [olo.py](olo.py) | olo | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Logba | [lgq.py](lgq.py) | lgq | rules | 4 | 0 | 27 | off | 1.0 |  |  |
| Logo | [log.py](log.py) | log | rules | 7 | 0 | 4 | off | 1.0 |  |  |
| Lombard | [lmo.py](lmo.py) | lmo | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Loniu | [los.py](los.py) | los | rules | 6 | 0 | 21 | off | 1.0 |  |  |
| Lopit | [lpx.py](lpx.py) | lpx | rules | 112 | 19 | 41 | suffix | 0.989 |  |  |
| Lote | [uvl.py](uvl.py) | uvl | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Lotha | [njh.py](njh.py) | njh | rules | 5 | 1 | 3 | off | 0.9 |  |  |
| Lou | [loj.py](loj.py) | loj | rules | 7 | 0 | 19 | off | 0.963 |  |  |
| Lower Grand Valley Dani | [dni.py](dni.py) | dni | rules | 10 | 6 | 32 | off | 0.904 |  |  |
| Lower Sorbian | [dsb.py](dsb.py) | dsb | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Lower Tanana | [taa.py](taa.py) | taa | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Loxicha Zapotec | [ztp.py](ztp.py) | ztp | rules | 10 | 0 | 11 | off | 0.609 |  |  |
| Luang | [lex.py](lex.py) | lex | rules | 4 | 0 | 24 | off | 1.0 |  |  |
| Luangiua | [ojv.py](ojv.py) | ojv | rules | 5 | 0 | 2 | off | 1.0 |  |  |
| Ludian | [lud.py](lud.py) | lud | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Luganda | [lug.py](lug.py) | lug | rules | 52 | 0 | 103 | off | 0.648 |  |  |
| Luiseño | [lui.py](lui.py) | lui | rules | 3 | 0 | 13 | off | 1.0 |  |  |
| Lule Saami | [smj.py](smj.py) | smj | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Lumun | [lmd.py](lmd.py) | lmd | rules | 3 | 0 | 7 | off |  |  |  |
| Lunda | [lun.py](lun.py) | lun | rules | 82 | 1 | 47 | off | 1.0 |  |  |
| Lunyole | [nuj.py](nuj.py) | nuj | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Luwo | [lwo.py](lwo.py) | lwo | rules | 54 | 1 | 70 | off | 0.972 |  |  |
| Luxembourgish | [ltz.py](ltz.py) | ltz | rules | 110 | 37 | 191 | off | 0.929 | 0.737 (0.643) |  |
| Lü | [khb.py](khb.py) | khb | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ma'di | [mhi.py](mhi.py) | mhi | rules | 27 | 0 | 17 | off | 0.941 |  |  |
| Maanyan | [mhy.py](mhy.py) | mhy | rules | 2 | 0 | 7 | off | 0.75 |  |  |
| Maba | [mde.py](mde.py) | mde | rules | 7 | 0 | 42 | off | 1.0 |  |  |
| Macanese | [mzs.py](mzs.py) | mzs | seeds | 8 | 0 | 7 | off |  |  | 0.0 |
| Macedonian | [mkd.py](mkd.py) | mkd | rules | 88 | 44 | 116 | off | 0.945 | 0.68 (0.683) |  |
| Macuxi | [mbc.py](mbc.py) | mbc | rules | 5 | 0 | 16 | off | 1.0 |  |  |
| Magahi | [mag.py](mag.py) | mag | rules | 1 | 0 | 19 | off | 0.84 |  |  |
| Maguindanao | [mdh.py](mdh.py) | mdh | rules | 8 | 0 | 8 | off | 1.0 |  |  |
| Maisin | [mbq.py](mbq.py) | mbq | rules | 11 | 0 | 72 | off | 0.963 |  |  |
| Maithili | [mai.py](mai.py) | mai | rules | 16 | 1 | 31 | off | 0.855 |  |  |
| Makah | [myh.py](myh.py) | myh | rules | 3 | 0 | 6 | off |  |  |  |
| Makalero | [mkz.py](mkz.py) | mkz | rules | 13 | 0 | 11 | off | 0.773 |  |  |
| Makasar | [mak.py](mak.py) | mak | rules | 1 | 0 | 3 | off |  |  |  |
| Makhuwa | [vmw.py](vmw.py) | vmw | rules | 2 | 0 | 16 | off | 1.0 |  |  |
| Mako | [wpc.py](wpc.py) | wpc | rules | 6 | 3 | 7 | off | 1.0 |  |  |
| Makuráp | [mpu.py](mpu.py) | mpu | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Malagasy | [plt.py](plt.py) | plt | rules | 5 | 0 | 16 | off | 1.0 |  |  |
| Malawi Lomwe | [lon.py](lon.py) | lon | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Malayalam | [mal.py](mal.py) | mal | rules | 11 | 1 | 6 | off | 1.0 | 0.958 (0.958) |  |
| Maleu | [mgl.py](mgl.py) | mgl | rules | 28 | 6 | 31 | off | 0.977 |  |  |
| Malgana | [vml.py](vml.py) | vml | rules | 61 | 8 | 51 | off | 0.667 |  |  |
| Mali (Baining) | [gcc.py](gcc.py) | gcc | rules | 22 | 10 | 24 | off | 0.971 |  |  |
| Maltese | [mlt.py](mlt.py) | mlt | rules | 12 | 3 | 84 | off | 0.919 | 0.0 (0.0) |  |
| Mam | [mam.py](mam.py) | mam | rules | 6 | 3 | 17 | off | 1.0 |  |  |
| Mambwe | [mgr.py](mgr.py) | mgr | rules | 11 | 0 | 30 | off | 0.733 |  |  |
| Manam | [mva.py](mva.py) | mva | rules | 1 | 0 | 1 | off | 1.0 |  |  |
| Manambu | [mle.py](mle.py) | mle | rules | 10 | 1 | 11 | off | 0.909 |  |  |
| Manange | [nmm.py](nmm.py) | nmm | rules | 1 | 0 | 7 | off | 1.0 |  |  |
| Manchu | [mnc.py](mnc.py) | mnc | rules | 10 | 13 | 11 | suffix | 1.0 | 0.967 (0.961) |  |
| Mandan | [mhq.py](mhq.py) | mhq | rules | 30 | 1 | 115 | off | 0.873 |  |  |
| Mandarin Chinese | [cmn.py](cmn.py) | cmn | rules | 6 | 0 | 0 | off |  | 1.0 (1.0) |  |
| Mandinka | [mnk.py](mnk.py) | mnk | rules | 6 | 0 | 2 | off | 1.0 |  |  |
| Manipuri | [mni.py](mni.py) | mni | rules | 11 | 2 | 62 | off | 0.957 |  |  |
| Mankanya | [knf.py](knf.py) | knf | rules | 2 | 0 | 2 | off | 1.0 |  |  |
| Mankiyali | [nlm.py](nlm.py) | nlm | rules | 41 | 19 | 90 | suffix | 0.862 |  |  |
| Mano | [mev.py](mev.py) | mev | rules | 3 | 0 | 4 | off | 1.0 |  |  |
| Mano (Mande-Sud) | [kxf.py](kxf.py) | kxf | rules | 1 | 0 | 6 | off | 1.0 |  |  |
| Mansi | [zns.py](zns.py) | zns | rules | 25 | 4 | 81 | off | 0.932 |  |  |
| Manx | [glv.py](glv.py) | glv | rules | 30 | 19 | 93 | off | 0.973 | 0.709 (0.739) |  |
| mao | [mao.py](mao.py) | mao | seeds | 8 | 2 | 0 | off |  |  | 0.0 |
| Mapudungun | [arn.py](arn.py) | arn | rules | 14 | 40 | 52 | off | 0.877 |  |  |
| Mara | [mrh.py](mrh.py) | mrh | rules | 4 | 0 | 4 | off | 0.9 |  |  |
| Maranao | [mrw.py](mrw.py) | mrw | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Marathi | [mar.py](mar.py) | mar | rules | 50 | 16 | 116 | off | 1.0 | 0.938 (0.938) |  |
| Mari (Cheremis) | [mhr.py](mhr.py) | mhr | rules | 80 | 77 | 168 | suffix | 0.925 |  |  |
| Maricopa | [mrc.py](mrc.py) | mrc | rules | 70 | 7 | 89 | suffix | 1.0 |  |  |
| Marshallese | [mah.py](mah.py) | mah | rules | 75 | 52 | 86 | suffix | 0.974 |  |  |
| Martuthunira | [vma.py](vma.py) | vma | rules | 23 | 19 | 15 | suffix | 1.0 |  |  |
| Masalit | [mls.py](mls.py) | mls | rules | 4 | 0 | 52 | off | 1.0 |  |  |
| Masbatenyo | [msb.py](msb.py) | msb | rules | 8 | 0 | 13 | off | 0.784 |  |  |
| Maskelynes | [klv.py](klv.py) | klv | rules | 7 | 2 | 11 | off | 1.0 |  |  |
| Matis | [mpq.py](mpq.py) | mpq | rules | 6 | 1 | 4 | off | 0.792 |  |  |
| Mato | [met.py](met.py) | met | rules | 1 | 0 | 9 | off | 1.0 |  |  |
| Matéq | [xem.py](xem.py) | xem | rules | 2 | 0 | 0 | off | 1.0 |  |  |
| Mavea | [mkv.py](mkv.py) | mkv | rules | 10 | 1 | 9 | off | 1.0 |  |  |
| Maybrat | [ayz.py](ayz.py) | ayz | rules | 17 | 0 | 48 | off | 0.909 |  |  |
| Mayogo | [mdm.py](mdm.py) | mdm | rules | 2 | 1 | 8 | off | 1.0 |  |  |
| Mazahua (Michoacan) | [mmc.py](mmc.py) | mmc | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Mazanderani | [mzn.py](mzn.py) | mzn | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Mbodomo | [gmm.py](gmm.py) | gmm | rules | 1 | 0 | 1 | off | 1.0 |  |  |
| Mbugwe | [mgz.py](mgz.py) | mgz | rules | 2 | 0 | 4 | off | 1.0 |  |  |
| Mbuko | [mqb.py](mqb.py) | mqb | rules | 1 | 0 | 4 | off |  |  |  |
| Mbyá Guaraní | [gun.py](gun.py) | gun | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Meche | [brx.py](brx.py) | brx | rules | 10 | 5 | 2 | suffix | 1.0 |  |  |
| Megleno-Romanian | [ruq.py](ruq.py) | ruq | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Mehek | [nux.py](nux.py) | nux | rules | 4 | 0 | 29 | off | 0.903 |  |  |
| Mehri | [gdq.py](gdq.py) | gdq | rules | 116 | 6 | 240 | off | 0.545 |  |  |
| Mehweb | [dar.py](dar.py) | dar | rules | 46 | 16 | 69 | suffix | 1.0 | 0.339 (0.35) |  |
| Mende | [sim.py](sim.py) | sim | rules | 12 | 2 | 7 | off | 1.0 |  |  |
| Menggwa Dla | [kbv.py](kbv.py) | kbv | rules | 4 | 0 | 22 | off | 1.0 |  |  |
| Menya | [mcr.py](mcr.py) | mcr | rules | 28 | 2 | 97 | off | 0.989 |  |  |
| Merei | [lmb.py](lmb.py) | lmb | rules | 10 | 1 | 17 | off | 0.686 |  |  |
| Meryam Mir | [ulk.py](ulk.py) | ulk | rules | 19 | 0 | 36 | off | 1.0 |  |  |
| Meskwaki | [sac.py](sac.py) | sac | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Mezquital Otomi | [ote.py](ote.py) | ote | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Meänkieli | [fit.py](fit.py) | fit | seeds | 8 | 1 | 2 | off |  |  | 0.0 |
| mga | [mga.py](mga.py) | mga | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| mhl | [mhl.py](mhl.py) | mhl | seeds | 4 | 0 | 8 | off |  |  | 0.0 |
| Miami | [mia.py](mia.py) | mia | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Mian | [mpt.py](mpt.py) | mpt | rules | 8 | 0 | 30 | off | 0.878 |  |  |
| Micmac | [mic.py](mic.py) | mic | rules | 49 | 4 | 133 | off | 0.785 |  |  |
| Middle Armenian | [axm.py](axm.py) | axm | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Middle Dutch | [dum.py](dum.py) | dum | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Middle English | [enm.py](enm.py) | enm | seeds | 8 | 2 | 2 | off |  |  | 0.0 |
| Middle High German | [gmh.py](gmh.py) | gmh | rules | 9 | 9 | 29 | off | 0.944 |  |  |
| Middle Low German | [gml.py](gml.py) | gml | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Middle Mongol | [xng.py](xng.py) | xng | rules | 4 | 0 | 16 | off | 1.0 |  |  |
| Mikasuki | [mik.py](mik.py) | mik | rules | 2 | 0 | 6 | off |  |  |  |
| Mingang Doso | [mko.py](mko.py) | mko | rules | 2 | 0 | 11 | off | 1.0 |  |  |
| Mingrelian | [xmf.py](xmf.py) | xmf | seeds | 8 | 1 | 1 | off |  |  | 0.0 |
| Mirandese | [mwl.py](mwl.py) | mwl | seeds | 8 | 1 | 2 | off |  |  | 0.0 |
| Mixtec (Alacatlatzala) | [mim.py](mim.py) | mim | rules | 13 | 1 | 10 | off | 1.0 |  |  |
| Mixtec (Magdalena Peñasco) | [xtm.py](xtm.py) | xtm | rules | 9 | 1 | 5 | off | 0.833 |  |  |
| Mixtec (Tezoatlán dialect) | [mxb.py](mxb.py) | mxb | rules | 7 | 0 | 2 | off | 1.0 |  |  |
| Mixteco de Zacatepec | [mza.py](mza.py) | mza | rules | 26 | 0 | 49 | off | 1.0 |  |  |
| Miya | [mkf.py](mkf.py) | mkf | rules | 38 | 15 | 86 | off | 0.894 |  |  |
| Mocovi | [moc.py](moc.py) | moc | rules | 24 | 4 | 21 | suffix | 1.0 |  |  |
| Modern Greek | [ell.py](ell.py) | ell | seeds | 8 | 1 | 2 | off |  |  | 0.0 |
| Modern Hebrew | [heb.py](heb.py) | heb | rules | 108 | 24 | 476 | off | 0.917 | 0.706 (0.724) |  |
| Mofu-Gudur | [mif.py](mif.py) | mif | rules | 4 | 0 | 13 | off | 1.0 |  |  |
| Moghol | [mhj.py](mhj.py) | mhj | rules | 14 | 3 | 51 | off | 0.871 |  |  |
| Mohawk | [moh.py](moh.py) | moh | rules | 7 | 0 | 20 | off | 0.938 |  |  |
| Mokilese | [mkj.py](mkj.py) | mkj | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Mokpe | [bri.py](bri.py) | bri | rules | 6 | 0 | 7 | off | 0.536 |  |  |
| Moksha | [mdf.py](mdf.py) | mdf | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Molala | [mbe.py](mbe.py) | mbe | rules | 13 | 8 | 15 | suffix | 0.9 |  |  |
| Momu | [mox.py](mox.py) | mox | rules | 25 | 11 | 94 | off | 0.95 |  |  |
| Momuna | [mqf.py](mqf.py) | mqf | rules | 16 | 3 | 23 | off | 0.908 |  |  |
| Mondunga | [ndt.py](ndt.py) | ndt | rules | 31 | 2 | 127 | off | 0.828 |  |  |
| Mongghul | [mjg.py](mjg.py) | mjg | rules | 4 | 2 | 17 | off | 0.917 | 0.537 (0.537) |  |
| Mongolian | [khk.py](khk.py) | khk | rules | 5 | 10 | 19 | off | 1.0 |  |  |
| Mono-Alu | [mte.py](mte.py) | mte | rules | 22 | 0 | 19 | off | 0.958 |  |  |
| Monumbo | [mxk.py](mxk.py) | mxk | rules | 37 | 1 | 144 | off | 0.874 |  |  |
| Morisyen | [mfe.py](mfe.py) | mfe | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Moroccan Arabic | [ary.py](ary.py) | ary | rules | 122 | 24 | 411 | off | 0.904 |  |  |
| Mosetén | [cas.py](cas.py) | cas | rules | 13 | 4 | 26 | suffix | 1.0 |  |  |
| Moskona | [mtj.py](mtj.py) | mtj | rules | 14 | 0 | 61 | off | 1.0 |  |  |
| Mossi | [mos.py](mos.py) | mos | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Motu | [meu.py](meu.py) | meu | rules | 2 | 0 | 8 | off | 1.0 |  |  |
| Motuna | [siw.py](siw.py) | siw | rules | 15 | 1 | 172 | off | 0.783 |  |  |
| Movima | [mzp.py](mzp.py) | mzp | rules | 19 | 0 | 25 | off | 0.667 |  |  |
| Mozambican Ngoni (Xingoni) | [xnq.py](xnq.py) | xnq | rules | 75 | 0 | 41 | off | 0.864 |  |  |
| Mualang | [mtd.py](mtd.py) | mtd | rules | 4 | 0 | 6 | off | 0.9 |  |  |
| Mubi | [mub.py](mub.py) | mub | rules | 4 | 6 | 15 | off | 1.0 |  |  |
| Mudburra | [dmw.py](dmw.py) | dmw | rules | 11 | 9 | 8 | suffix | 1.0 |  |  |
| Muduga | [udg.py](udg.py) | udg | rules | 4 | 4 | 7 | off | 1.0 |  |  |
| Mukri Kurdish | [ckb.py](ckb.py) | ckb | rules | 34 | 18 | 228 | off | 0.656 | 0.525 (0.586) |  |
| Muna | [mnb.py](mnb.py) | mnb | rules | 5 | 1 | 22 | off | 1.0 |  |  |
| Mundabli | [boe.py](boe.py) | boe | rules | 77 | 4 | 31 | off | 0.901 |  |  |
| Mundari | [unr.py](unr.py) | unr | rules | 175 | 23 | 135 | suffix | 0.914 |  |  |
| Mundurukú | [myu.py](myu.py) | myu | rules | 29 | 1 | 58 | off | 0.744 | 0.743 (0.743) |  |
| Mungbam | [mij.py](mij.py) | mij | rules | 29 | 0 | 29 | off |  |  |  |
| Mursi | [muz.py](muz.py) | muz | rules | 229 | 41 | 219 | off | 0.917 |  |  |
| Murui | [huu.py](huu.py) | huu | rules | 1 | 0 | 9 | off | 1.0 |  |  |
| Muruwari | [zmu.py](zmu.py) | zmu | rules | 19 | 3 | 32 | off | 0.915 |  |  |
| Musom | [msu.py](msu.py) | msu | rules | 7 | 3 | 9 | off | 1.0 |  |  |
| Mussau | [emi.py](emi.py) | emi | rules | 1 | 0 | 11 | off | 1.0 |  |  |
| Mutsun | [css.py](css.py) | css | rules | 10 | 4 | 30 | suffix | 1.0 |  |  |
| Mwani | [wmw.py](wmw.py) | wmw | rules | 37 | 0 | 208 | off | 0.98 |  |  |
| Mwera | [mwe.py](mwe.py) | mwe | rules | 38 | 5 | 218 | off | 0.707 |  |  |
| Mwotlap | [mlv.py](mlv.py) | mlv | rules | 13 | 3 | 39 | off | 1.0 |  |  |
| Máku | [xak.py](xak.py) | xak | rules | 8 | 0 | 1 | off | 1.0 |  |  |
| Māori | [mri.py](mri.py) | mri | rules | 8 | 0 | 6 | off | 1.0 |  |  |
| Naasioi | [nas.py](nas.py) | nas | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Nabak | [naf.py](naf.py) | naf | rules | 4 | 0 | 17 | off | 1.0 |  |  |
| Nabaloi | [ibl.py](ibl.py) | ibl | rules | 6 | 0 | 17 | off | 1.0 |  |  |
| Naga Pidgin | [nag.py](nag.py) | nag | seeds | 8 | 1 | 2 | off |  |  | 0.0 |
| Nahavaq | [sns.py](sns.py) | sns | rules | 8 | 2 | 6 | off | 1.0 |  |  |
| Nahuatl | [xpo.py](xpo.py) | xpo | rules | 4 | 0 | 4 | off | 1.0 |  |  |
| Najamba Dogon | [dbu.py](dbu.py) | dbu | rules | 132 | 34 | 60 | suffix | 0.992 |  |  |
| Najdi Arabic | [ars.py](ars.py) | ars | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Nalik | [nal.py](nal.py) | nal | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Nalögo | [nlz.py](nlz.py) | nlz | rules | 2 | 0 | 0 | off | 1.0 |  |  |
| Nama (Namibia) | [naq.py](naq.py) | naq | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Naman | [lzl.py](lzl.py) | lzl | rules | 17 | 3 | 108 | off | 0.987 |  |  |
| Nambikwara | [nab.py](nab.py) | nab | rules | 17 | 2 | 40 | suffix | 0.919 |  |  |
| Namtrik | [ttk.py](ttk.py) | ttk | rules | 35 | 7 | 13 | suffix | 0.991 |  |  |
| Namuyi | [nmy.py](nmy.py) | nmy | rules | 9 | 2 | 7 | off | 1.0 |  |  |
| Nanga | [nzz.py](nzz.py) | nzz | rules | 86 | 26 | 56 | suffix | 0.934 |  |  |
| Nara | [nrb.py](nrb.py) | nrb | rules | 18 | 3 | 80 | off | 0.933 |  |  |
| Narragansett | [mof.py](mof.py) | mof | rules | 24 | 10 | 85 | off | 0.822 |  |  |
| Narrinyeri | [nay.py](nay.py) | nay | rules | 8 | 0 | 41 | off | 1.0 |  |  |
| Nauruan | [nau.py](nau.py) | nau | rules | 23 | 3 | 29 | off | 0.818 |  |  |
| Navajo | [nav.py](nav.py) | nav | rules | 31 | 0 | 73 | off | 0.608 |  |  |
| Nchane | [ncr.py](ncr.py) | ncr | rules | 51 | 0 | 48 | off | 0.818 |  |  |
| Ndau | [ndc.py](ndc.py) | ndc | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Ndengeleko | [ndg.py](ndg.py) | ndg | rules | 25 | 0 | 10 | off | 0.846 |  |  |
| Ndut | [ndv.py](ndv.py) | ndv | rules | 3 | 0 | 6 | off | 0.615 |  |  |
| Nehan | [nsn.py](nsn.py) | nsn | rules | 1 | 0 | 8 | off | 1.0 |  |  |
| Nend | [anh.py](anh.py) | anh | rules | 3 | 0 | 11 | off | 1.0 |  |  |
| Nenets | [yrk.py](yrk.py) | yrk | rules | 48 | 25 | 228 | off | 0.75 | 0.353 (0.372) |  |
| Neo-Mandaic | [mid.py](mid.py) | mid | rules | 34 | 5 | 70 | suffix | 0.971 |  |  |
| Nepali | [npi.py](npi.py) | npi | rules | 29 | 11 | 52 | suffix | 0.755 |  |  |
| Neverver | [lgk.py](lgk.py) | lgk | rules | 2 | 0 | 25 | off | 1.0 |  |  |
| Neve‘ei | [vnm.py](vnm.py) | vnm | rules | 4 | 0 | 8 | off | 1.0 |  |  |
| Nez Perce | [nez.py](nez.py) | nez | rules | 20 | 0 | 34 | off | 1.0 |  |  |
| Ngalakan | [ngk.py](ngk.py) | ngk | rules | 25 | 14 | 11 | suffix | 0.967 |  |  |
| Ngambay | [sba.py](sba.py) | sba | rules | 9 | 0 | 17 | off |  |  |  |
| Nganasan | [nio.py](nio.py) | nio | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Ngardi | [rxd.py](rxd.py) | rxd | rules | 15 | 8 | 27 | suffix | 1.0 |  |  |
| Ngarinyin | [ung.py](ung.py) | ung | rules | 3 | 0 | 13 | off | 1.0 |  |  |
| Ngarla | [nrk.py](nrk.py) | nrk | rules | 14 | 6 | 32 | suffix | 0.933 |  |  |
| Ngazidja Comorian | [zdj.py](zdj.py) | zdj | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ngigua de San Marcos Tlacoyalco | [pls.py](pls.py) | pls | rules | 29 | 0 | 89 | off | 0.928 |  |  |
| Ngiyamba | [wyb.py](wyb.py) | wyb | rules | 3 | 0 | 7 | off | 1.0 |  |  |
| Ngizim | [ngi.py](ngi.py) | ngi | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Nhanda | [nha.py](nha.py) | nha | rules | 21 | 16 | 23 | suffix | 0.911 |  |  |
| Nhengatu | [yrl.py](yrl.py) | yrl | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Nias Selatan | [nia.py](nia.py) | nia | rules | 2 | 0 | 8 | off | 1.0 |  |  |
| Nihali | [nll.py](nll.py) | nll | rules | 3 | 0 | 9 | off | 0.727 |  |  |
| Nimboran | [nir.py](nir.py) | nir | rules | 46 | 0 | 199 | off | 0.601 |  |  |
| Ninde | [mwi.py](mwi.py) | mwi | rules | 2 | 2 | 0 | off | 1.0 |  |  |
| Nipmuck | [xlo.py](xlo.py) | xlo | rules | 2 | 0 | 6 | off | 1.0 |  |  |
| Nisga'a | [ncg.py](ncg.py) | ncg | rules | 3 | 0 | 3 | off |  |  |  |
| Niuean | [niu.py](niu.py) | niu | rules | 1 | 0 | 10 | off | 1.0 |  |  |
| Nivacle | [cag.py](cag.py) | cag | rules | 10 | 0 | 67 | off | 1.0 |  |  |
| Nkonya | [nko.py](nko.py) | nko | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Nobiin | [fia.py](fia.py) | fia | rules | 2 | 0 | 21 | off | 0.917 |  |  |
| Nomlaki | [wit.py](wit.py) | wit | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Noon | [snf.py](snf.py) | snf | rules | 11 | 1 | 14 | off | 1.0 |  |  |
| Noone | [nhu.py](nhu.py) | nhu | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| North Saami | [sme.py](sme.py) | sme | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| North Tanna | [tnn.py](tnn.py) | tnn | rules | 2 | 0 | 13 | off | 1.0 |  |  |
| North-Central Talysh | [tly.py](tly.py) | tly | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Northeastern Thai | [tts.py](tts.py) | tts | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Northern Kurdish (Kurmanji) | [kmr.py](kmr.py) | kmr | rules | 24 | 17 | 157 | off | 0.927 |  |  |
| Northern Kurdish (Kurmanji) (Hewrami dialect) | [kmr_hewrami.py](kmr_hewrami.py) |  | rules | 16 | 13 | 60 | off | 0.829 |  |  |
| Northern Kurdish (Kurmanji) (historical stage) | [kmr_hist.py](kmr_hist.py) |  | rules | 6 | 0 | 10 | off | 0.909 |  |  |
| Northern Lushootseed | [lut.py](lut.py) | lut | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Northern Paiute | [pao.py](pao.py) | pao | rules | 12 | 1 | 12 | off | 1.0 |  |  |
| Northern Pame | [pmq.py](pmq.py) | pmq | rules | 1 | 0 | 2 | off |  |  |  |
| Northern Qiang | [cng.py](cng.py) | cng | rules | 4 | 2 | 6 | off | 1.0 |  |  |
| Northern Tepehuan | [ntp.py](ntp.py) | ntp | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Northern Thai | [nod.py](nod.py) | nod | seeds | 8 | 0 | 8 | off |  |  |  |
| Northern Tlaxiaco Mixtec | [xtn.py](xtn.py) | xtn | rules | 15 | 0 | 10 | off | 0.963 |  |  |
| Norwegian | [nor.py](nor.py) | nor | rules | 102 | 15 | 62 | suffix | 0.975 |  |  |
| nrf | [nrf.py](nrf.py) | nrf | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Nuosu | [iii.py](iii.py) | iii | rules | 12 | 3 | 2 | off | 1.0 |  |  |
| Nuxalk | [blc.py](blc.py) | blc | rules | 9 | 5 | 17 | off | 1.0 |  |  |
| Nyang'i | [nyp.py](nyp.py) | nyp | rules | 14 | 0 | 14 | off | 1.0 |  |  |
| Nyangumarta | [nna.py](nna.py) | nna | rules | 16 | 6 | 64 | off | 0.856 |  |  |
| Nyanja | [nya.py](nya.py) | nya | rules | 20 | 0 | 46 | off | 0.688 |  |  |
| Nyankole | [nyn.py](nyn.py) | nyn | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Nyulnyul | [nyv.py](nyv.py) | nyv | rules | 2 | 0 | 8 | off |  |  |  |
| Nzadi | [nzd.py](nzd.py) | nzd | rules | 41 | 0 | 37 | off | 0.95 |  |  |
| N||ng | [ngh.py](ngh.py) | ngh | seeds | 8 | 1 | 3 | off |  |  | 0.0 |
| Náhuat | [ppl.py](ppl.py) | ppl | rules | 89 | 38 | 437 | suffix | 0.968 |  |  |
| Náhuatl (Mecayapan y Tatahuicapan de Juárez) | [nhx.py](nhx.py) | nhx | rules | 51 | 21 | 149 | off | 0.972 |  |  |
| Névome | [ood.py](ood.py) | ood | rules | 30 | 3 | 37 | off | 0.968 |  |  |
| Ocaina | [oca.py](oca.py) | oca | rules | 1 | 0 | 0 | off | 1.0 |  |  |
| Occidental | [occ.py](occ.py) | occ | rules | 3 | 0 | 3 | off | 1.0 |  |  |
| Occitan | [oci.py](oci.py) | oci | seeds | 3 | 1 | 6 | off |  |  | 0.0 |
| Odia | [ory.py](ory.py) | ory | rules | 5 | 0 | 18 | off | 0.952 |  |  |
| Ojibwe | [otw.py](otw.py) | otw | rules | 13 | 0 | 36 | off | 0.911 |  |  |
| Okanagan (Colville) | [oka.py](oka.py) | oka | rules | 3 | 0 | 12 | off | 1.0 |  |  |
| okm | [okm.py](okm.py) | okm | seeds | 8 | 2 | 4 | off |  |  |  |
| Oko | [oks.py](oks.py) | oks | rules | 8 | 0 | 22 | off | 1.0 |  |  |
| Oksapmin | [opm.py](opm.py) | opm | rules | 5 | 0 | 35 | off | 0.844 |  |  |
| Old Church Slavonic | [chu.py](chu.py) | chu | rules | 132 | 69 | 539 | suffix | 0.767 | 0.224 (0.22) |  |
| Old Dutch-Old Frankish | [odt.py](odt.py) | odt | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Old English | [ang.py](ang.py) | ang | rules | 23 | 18 | 50 | suffix | 0.983 | 0.584 (0.584) |  |
| Old French | [fro.py](fro.py) | fro | rules | 43 | 16 | 105 | off | 0.912 | 0.507 (0.496) |  |
| Old Frisian | [ofs.py](ofs.py) | ofs | rules | 41 | 16 | 104 | suffix | 0.974 |  |  |
| Old Georgian | [oge.py](oge.py) | oge | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Old High German | [goh.py](goh.py) | goh | rules | 17 | 6 | 28 | off | 0.818 |  |  |
| Old Irish | [sga.py](sga.py) | sga | rules | 44 | 12 | 188 | off | 0.864 | 0.353 (0.356) |  |
| Old Japanese | [ojp.py](ojp.py) | ojp | rules | 6 | 3 | 13 | off | 0.879 |  |  |
| Old Norse | [non.py](non.py) | non | rules | 28 | 30 | 165 | off | 0.978 |  |  |
| Old Nubian | [onw.py](onw.py) | onw | rules | 2 | 0 | 16 | off | 1.0 |  |  |
| Old Persian | [ope.py](ope.py) | ope | rules | 4 | 0 | 21 | off | 1.0 |  |  |
| Old Persian (ca. 600-400 B.C.) | [peo.py](peo.py) | peo | seeds | 8 | 2 | 2 | off |  |  | 0.0 |
| Old Provençal | [pro.py](pro.py) | pro | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Old Prussian | [prg.py](prg.py) | prg | rules | 4 | 3 | 8 | off | 0.947 |  |  |
| Old Russian | [orv.py](orv.py) | orv | rules | 6 | 0 | 25 | off | 0.897 | 0.3 (0.3) |  |
| Old Saxon | [osx.py](osx.py) | osx | rules | 4 | 4 | 8 | off | 1.0 |  |  |
| Old Spanish | [osp.py](osp.py) | osp | seeds | 8 | 1 | 1 | off |  |  | 0.0 |
| Old Turkic | [oui.py](oui.py) | oui | rules | 11 | 14 | 38 | off | 0.974 |  |  |
| Old Welsh | [owl.py](owl.py) | owl | rules | 1 | 0 | 4 | off | 1.0 |  |  |
| Ollari Gadaba | [gdb.py](gdb.py) | gdb | rules | 19 | 16 | 25 | off | 0.951 |  |  |
| Olo | [ong.py](ong.py) | ong | rules | 55 | 0 | 7 | off | 1.0 |  |  |
| Omaha-Ponca | [oma.py](oma.py) | oma | rules | 2 | 0 | 4 | off | 1.0 |  |  |
| Omani Arabic | [acx.py](acx.py) | acx | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Oneida | [one.py](one.py) | one | rules | 3 | 0 | 12 | off | 1.0 |  |  |
| Onondaga | [ono.py](ono.py) | ono | rules | 5 | 0 | 76 | off | 1.0 |  |  |
| orm | [orm.py](orm.py) | orm | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Ormuri | [oru.py](oru.py) | oru | rules | 2 | 1 | 8 | off | 1.0 |  |  |
| Orokaiva | [okv.py](okv.py) | okv | rules | 13 | 12 | 52 | off | 0.974 |  |  |
| Orungu | [mye.py](mye.py) | mye | rules | 7 | 0 | 22 | off | 1.0 |  |  |
| Orya | [ury.py](ury.py) | ury | rules | 17 | 0 | 34 | off | 0.957 |  |  |
| Osage | [osa.py](osa.py) | osa | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Oscan | [osc.py](osc.py) | osc | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Oshindonga (Ndonga) | [ndo.py](ndo.py) | ndo | rules | 9 | 1 | 3 | off | 1.0 |  |  |
| Oti | [oti.py](oti.py) | oti | rules | 28 | 14 | 22 | off | 0.955 |  |  |
| Ottoman Turkish | [ota.py](ota.py) | ota | rules | 36 | 6 | 244 | off | 0.654 | 0.488 (0.487) |  |
| ovd | [ovd.py](ovd.py) | ovd | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Owiniga | [owi.py](owi.py) | owi | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Paama | [pma.py](pma.py) | pma | rules | 11 | 12 | 60 | suffix | 1.0 |  |  |
| Pacoh | [pac.py](pac.py) | pac | rules | 12 | 2 | 16 | off | 0.833 |  |  |
| Pagibete | [pae.py](pae.py) | pae | rules | 8 | 1 | 12 | off | 1.0 |  |  |
| Pahari Potwari | [phr.py](phr.py) | phr | seeds | 8 | 1 | 6 | off |  |  |  |
| Palantla Chinantec | [cpa.py](cpa.py) | cpa | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Palauan | [pau.py](pau.py) | pau | rules | 52 | 5 | 103 | off | 0.854 |  |  |
| Paleni (pale) | [pnl.py](pnl.py) | pnl | rules | 83 | 15 | 34 | suffix | 1.0 |  |  |
| Pali | [pli.py](pli.py) | pli | rules | 18 | 16 | 42 | off | 0.889 | 0.322 (0.319) |  |
| Palikur | [plu.py](plu.py) | plu | rules | 32 | 0 | 50 | off | 0.955 |  |  |
| Palor | [fap.py](fap.py) | fap | rules | 2 | 0 | 2 | off | 1.0 |  |  |
| Paluai | [blq.py](blq.py) | blq | rules | 2 | 0 | 22 | off | 1.0 |  |  |
| Palula | [phl.py](phl.py) | phl | rules | 83 | 20 | 148 | off | 0.919 |  |  |
| Pampanga | [pam.py](pam.py) | pam | rules | 37 | 8 | 86 | off | 0.856 |  |  |
| Panamint Shoshone | [par.py](par.py) | par | rules | 37 | 17 | 63 | suffix | 0.967 |  |  |
| Panare | [pbh.py](pbh.py) | pbh | rules | 19 | 0 | 72 | off | 0.938 |  |  |
| Pangkhua | [pkh.py](pkh.py) | pkh | rules | 2 | 0 | 4 | off | 1.0 |  |  |
| Panytyima | [pnw.py](pnw.py) | pnw | rules | 17 | 4 | 17 | off | 1.0 |  |  |
| Paoula | [pmx.py](pmx.py) | pmx | rules | 12 | 4 | 2 | off | 1.0 |  |  |
| Papapana | [ppn.py](ppn.py) | ppn | rules | 5 | 0 | 4 | off | 1.0 |  |  |
| Papuan Malay | [pmy.py](pmy.py) | pmy | rules | 8 | 0 | 0 | off | 1.0 |  |  |
| Parachi | [prc.py](prc.py) | prc | rules | 10 | 1 | 27 | off | 0.974 |  |  |
| Paresi-Haliti | [pab.py](pab.py) | pab | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Parintintin | [wir.py](wir.py) | wir | rules | 2 | 1 | 0 | off | 1.0 |  |  |
| Parkatêjê | [gvp.py](gvp.py) | gvp | rules | 2 | 0 | 5 | off | 0.667 |  |  |
| Pashai | [psh.py](psh.py) | psh | rules | 40 | 35 | 36 | suffix | 0.822 |  |  |
| Pashto | [wne.py](wne.py) | wne | rules | 54 | 9 | 81 | off | 0.805 |  |  |
| Passamaquoddy-Maliseet | [pqm.py](pqm.py) | pqm | rules | 18 | 4 | 112 | off | 0.951 |  |  |
| Patwin | [pwi.py](pwi.py) | pwi | rules | 6 | 1 | 7 | off |  |  |  |
| Paunaka | [pnk.py](pnk.py) | pnk | rules | 2 | 0 | 8 | off | 1.0 |  |  |
| Pech | [pay.py](pay.py) | pay | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Pennsylvania German | [pdc.py](pdc.py) | pdc | rules | 7 | 2 | 30 | off | 0.982 |  |  |
| Pere | [mka.py](mka.py) | mka | rules | 71 | 15 | 63 | suffix | 1.0 |  |  |
| Peripheral Mongolian | [mvf.py](mvf.py) | mvf | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Phan Rang Cham | [cjm.py](cjm.py) | cjm | rules | 9 | 0 | 0 | off | 1.0 |  |  |
| Phoenician | [phn.py](phn.py) | phn | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Phrygian | [xpg.py](xpg.py) | xpg | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Picard | [pcd.py](pcd.py) | pcd | seeds | 8 | 2 | 1 | off |  |  | 0.0 |
| Piemontese | [pms.py](pms.py) | pms | seeds | 8 | 1 | 2 | off |  |  | 0.0 |
| Pilagá | [plg.py](plg.py) | plg | rules | 87 | 16 | 52 | suffix | 0.894 |  |  |
| Pima Bajo | [pia.py](pia.py) | pia | rules | 39 | 3 | 44 | off | 0.927 |  |  |
| Pingelapese | [pif.py](pif.py) | pif | rules | 8 | 7 | 16 | off | 1.0 |  |  |
| Pirahã | [myp.py](myp.py) | myp | rules | 15 | 0 | 13 | off | 1.0 |  |  |
| Piro | [pie.py](pie.py) | pie | rules | 2 | 0 | 6 | off | 1.0 |  |  |
| Pite Saami | [sje.py](sje.py) | sje | rules | 60 | 57 | 284 | off | 0.952 |  |  |
| Pitjantjatjara | [pjt.py](pjt.py) | pjt | rules | 23 | 4 | 41 | suffix | 0.921 |  |  |
| Plautdietsch | [pdt.py](pdt.py) | pdt | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Pnar | [pbv.py](pbv.py) | pbv | rules | 5 | 0 | 0 | off | 1.0 |  |  |
| Pohnpeian | [pon.py](pon.py) | pon | seeds | 8 | 0 | 7 | off |  |  | 0.0 |
| Polabian | [pox.py](pox.py) | pox | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Polish | [pol.py](pol.py) | pol | rules | 296 | 304 | 602 | suffix | 0.979 | 0.573 (0.509) |  |
| Pomak | [qpm.py](qpm.py) | qpm | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Pomo (Southern) | [peq.py](peq.py) | peq | rules | 5 | 0 | 9 | off |  |  |  |
| Portuguese | [por.py](por.py) | por | rules | 64 | 155 | 500 | suffix | 0.975 | 0.612 (0.666) |  |
| Portuguese (historical stage) | [por_hist.py](por_hist.py) |  | rules | 6 | 1 | 18 | off | 1.0 |  |  |
| Potawatomi | [pot.py](pot.py) | pot | rules | 42 | 5 | 121 | off | 0.748 |  |  |
| Pouye (bye) | [bye.py](bye.py) | bye | rules | 4 | 0 | 8 | off | 1.0 |  |  |
| pra | [pra.py](pra.py) | pra | seeds | 8 | 0 | 8 | off |  |  |  |
| Prakrit | [pka.py](pka.py) | pka | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Prakrit | [qpp.py](qpp.py) | qpp | rules | 2 | 0 | 14 | off | 1.0 |  |  |
| Proto-Bantu | [bnt.py](bnt.py) | bnt | rules | 2 | 0 | 3 | off | 1.0 |  |  |
| Puinave | [pui.py](pui.py) | pui | rules | 16 | 1 | 27 | off | 1.0 |  |  |
| Pukapukan | [pkp.py](pkp.py) | pkp | rules | 23 | 0 | 20 | off | 0.911 |  |  |
| Pulaar | [fuc.py](fuc.py) | fuc | rules | 43 | 2 | 40 | off | 0.564 |  |  |
| Pular | [fuf.py](fuf.py) | fuf | rules | 45 | 14 | 59 | off | 0.901 |  |  |
| Punic | [xpu.py](xpu.py) | xpu | rules | 1 | 0 | 6 | off | 1.0 |  |  |
| Punjabi | [pan.py](pan.py) | pan | rules | 8 | 0 | 33 | off | 1.0 | 0.759 (0.759) |  |
| Punu | [puu.py](puu.py) | puu | rules | 7 | 0 | 12 | off | 1.0 |  |  |
| Purik | [prx.py](prx.py) | prx | rules | 15 | 7 | 30 | suffix | 1.0 |  |  |
| Purépecha | [tsz.py](tsz.py) | tsz | rules | 14 | 2 | 33 | suffix | 0.538 |  |  |
| pus | [pus.py](pus.py) | pus | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Puyuma | [pyu.py](pyu.py) | pyu | rules | 22 | 6 | 65 | off | 0.99 |  |  |
| Pólrì | [muo.py](muo.py) | muo | rules | 7 | 0 | 5 | off | 1.0 |  |  |
| Q'eqchi' | [kek.py](kek.py) | kek | rules | 251 | 4 | 137 | off | 0.557 |  |  |
| Qiang | [qxs.py](qxs.py) | qxs | rules | 9 | 3 | 16 | off | 1.0 |  |  |
| Quechua (Bolivian) | [qul.py](qul.py) | qul | rules | 21 | 2 | 93 | off | 0.532 |  |  |
| Quechua (Cuzco) | [quz.py](quz.py) | quz | rules | 47 | 119 | 132 | suffix | 0.902 |  |  |
| Quenya | [qya.py](qya.py) | qya | rules | 7 | 40 | 91 | off | 0.99 |  |  |
| Quichua | [qvo.py](qvo.py) | qvo | rules | 2 | 0 | 21 | off | 1.0 |  |  |
| Quileute | [qui.py](qui.py) | qui | rules | 10 | 0 | 10 | off | 1.0 |  |  |
| Rabha | [rah.py](rah.py) | rah | rules | 5 | 4 | 0 | off | 1.0 |  |  |
| Rajbanshi | [rjs.py](rjs.py) | rjs | rules | 11 | 0 | 47 | off | 1.0 |  |  |
| Raji | [rji.py](rji.py) | rji | rules | 3 | 0 | 2 | off | 1.0 |  |  |
| Rapanui | [rap.py](rap.py) | rap | rules | 1 | 0 | 6 | off | 1.0 |  |  |
| Rawa | [rwo.py](rwo.py) | rwo | rules | 6 | 1 | 2 | off | 1.0 |  |  |
| Rawang | [raw.py](raw.py) | raw | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Rembarnga | [rmb.py](rmb.py) | rmb | rules | 1 | 0 | 0 | off |  |  |  |
| Rennell and Bellona | [mnv.py](mnv.py) | mnv | rules | 2 | 0 | 2 | off | 1.0 |  |  |
| Resígaro | [rgr.py](rgr.py) | rgr | rules | 4 | 0 | 4 | off | 1.0 |  |  |
| Rikbaktsa | [rkb.py](rkb.py) | rkb | rules | 6 | 0 | 22 | off | 0.714 |  |  |
| Rohingya | [rhg.py](rhg.py) | rhg | rules | 20 | 8 | 11 | suffix | 1.0 |  |  |
| rom | [rom.py](rom.py) | rom | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Romagnol | [rgn.py](rgn.py) | rgn | seeds | 8 | 2 | 2 | off |  |  | 0.0 |
| Romanian | [ron.py](ron.py) | ron | rules | 145 | 58 | 471 | off | 0.914 | 0.455 (0.472) |  |
| Romansh (Sursilvan/Sutsilvan/Sutselvan/Vallader/Puter) | [roh.py](roh.py) | roh | rules | 48 | 48 | 103 | suffix | 0.965 |  |  |
| Romeyka | [pnt.py](pnt.py) | pnt | rules | 28 | 6 | 140 | off | 0.925 |  |  |
| Ronga | [rng.py](rng.py) | rng | rules | 5 | 0 | 47 | off | 1.0 |  |  |
| Rongpo; Byangsi; Darma; Chaudangsi; Raji | [rnp.py](rnp.py) | rnp | rules | 9 | 5 | 34 | off | 0.987 |  |  |
| Rotuman | [rtm.py](rtm.py) | rtm | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Roviana | [rug.py](rug.py) | rug | rules | 7 | 0 | 12 | off | 0.842 |  |  |
| rsk | [rsk.py](rsk.py) | rsk | seeds | 8 | 2 | 3 | off |  |  | 0.0 |
| Rundi | [run.py](run.py) | run | rules | 66 | 0 | 190 | off | 0.933 |  |  |
| Runyambo | [now.py](now.py) | now | rules | 22 | 0 | 51 | off | 0.946 |  |  |
| Russia Buriat | [bxr.py](bxr.py) | bxr | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Russian | [rus.py](rus.py) | rus | rules | 141 | 157 | 189 | suffix-keep-lemma-endings | 0.992 | 0.58 (0.494) |  |
| Rusyn | [rue.py](rue.py) | rue | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Rutul | [rut.py](rut.py) | rut | rules | 8 | 0 | 35 | off | 1.0 |  |  |
| Ruuli | [ruc.py](ruc.py) | ruc | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| S'gaw Karen | [ksw.py](ksw.py) | ksw | rules | 2 | 0 | 3 | off | 1.0 |  |  |
| Sa'a | [apb.py](apb.py) | apb | rules | 14 | 0 | 3 | off | 0.923 |  |  |
| Saafi | [sav.py](sav.py) | sav | rules | 10 | 4 | 11 | suffix | 1.0 |  |  |
| Sabaic | [xsa.py](xsa.py) | xsa | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Safaitic | [xna.py](xna.py) | xna | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Saho | [ssy.py](ssy.py) | ssy | rules | 12 | 14 | 64 | suffix | 0.957 |  |  |
| Sakao | [sku.py](sku.py) | sku | rules | 18 | 1 | 11 | off | 1.0 |  |  |
| Sakha | [sah.py](sah.py) | sah | rules | 5 | 0 | 24 | off | 0.941 | 0.569 (0.569) |  |
| Salar | [slr.py](slr.py) | slr | seeds | 8 | 2 | 4 | off |  |  | 0.0 |
| Salinan | [sln.py](sln.py) | sln | rules | 5 | 0 | 5 | off | 1.0 |  |  |
| Salt-Yui | [sll.py](sll.py) | sll | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Samaritan | [smp.py](smp.py) | smp | rules | 6 | 0 | 39 | off | 1.0 |  |  |
| Samba Leko | [ndi.py](ndi.py) | ndi | rules | 1 | 0 | 14 | off | 1.0 |  |  |
| Samoan | [smo.py](smo.py) | smo | rules | 58 | 2 | 29 | off | 0.922 |  |  |
| San Pedro Amuzgos Amuzgo | [azg.py](azg.py) | azg | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Sandawe | [sad.py](sad.py) | sad | rules | 21 | 3 | 49 | off | 1.0 |  |  |
| Sanskrit | [san.py](san.py) | san | seeds | 8 | 2 | 0 | off |  |  |  |
| Santali | [sat.py](sat.py) | sat | rules | 37 | 25 | 184 | off | 0.939 |  |  |
| Saraiki | [skr.py](skr.py) | skr | rules | 2 | 0 | 4 | off | 1.0 |  |  |
| Sardinian (Campidanese) | [sro.py](sro.py) | sro | rules | 34 | 41 | 232 | suffix | 1.0 |  |  |
| Sassarese Sardinian | [sdc.py](sdc.py) | sdc | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Savosavo | [svs.py](svs.py) | svs | rules | 12 | 5 | 37 | off | 0.887 |  |  |
| Scots | [sco.py](sco.py) | sco | seeds | 8 | 3 | 0 | off |  |  | 0.0 |
| Scottish Gaelic | [gla.py](gla.py) | gla | rules | 154 | 24 | 202 | off | 0.92 | 0.684 (0.709) |  |
| Sedang | [sed.py](sed.py) | sed | rules | 3 | 0 | 2 | off | 1.0 |  |  |
| Seimat | [ssg.py](ssg.py) | ssg | rules | 3 | 0 | 5 | off | 1.0 |  |  |
| Selaru | [slu.py](slu.py) | slu | rules | 5 | 0 | 6 | off | 1.0 |  |  |
| Selepet | [spl.py](spl.py) | spl | rules | 7 | 0 | 24 | off | 1.0 |  |  |
| Seletar | [ors.py](ors.py) | ors | rules | 3 | 0 | 1 | off | 1.0 |  |  |
| Selk'nam | [ona.py](ona.py) | ona | rules | 2 | 0 | 6 | off | 1.0 |  |  |
| Sema | [nsm.py](nsm.py) | nsm | rules | 21 | 0 | 23 | off | 0.873 |  |  |
| Semai | [sea.py](sea.py) | sea | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Semelai | [sza.py](sza.py) | sza | rules | 4 | 0 | 1 | off | 1.0 |  |  |
| Seneca | [see.py](see.py) | see | rules | 29 | 1 | 461 | off | 0.597 |  |  |
| Senga | [nse.py](nse.py) | nse | rules | 2 | 0 | 16 | off | 1.0 |  |  |
| Senhaja Berber | [sjs.py](sjs.py) | sjs | rules | 14 | 4 | 14 | off | 1.0 |  |  |
| Sentani | [set.py](set.py) | set | rules | 13 | 0 | 145 | off | 0.926 |  |  |
| Serbo-Croatian | [hbs.py](hbs.py) | hbs | rules | 94 | 62 | 327 | suffix | 0.907 |  |  |
| Sere | [swf.py](swf.py) | swf | rules | 1 | 0 | 6 | off | 0.778 |  |  |
| Sereer Saafi | [srr.py](srr.py) | srr | rules | 10 | 4 | 14 | suffix | 1.0 |  |  |
| Seri | [sei.py](sei.py) | sei | rules | 162 | 26 | 114 | off | 0.777 |  |  |
| sgs | [sgs.py](sgs.py) | sgs | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Shambala | [ksb.py](ksb.py) | ksb | rules | 10 | 0 | 47 | off | 1.0 |  |  |
| Shan | [shn.py](shn.py) | shn | seeds | 8 | 0 | 8 | off |  |  |  |
| Shawnee | [sjw.py](sjw.py) | sjw | rules | 14 | 0 | 30 | off | 1.0 |  |  |
| Sheko | [she.py](she.py) | she | rules | 23 | 10 | 19 | suffix | 1.0 |  |  |
| Sherbro | [bun.py](bun.py) | bun | rules | 31 | 1 | 22 | off | 0.917 |  |  |
| Sherpa | [scp.py](scp.py) | scp | rules | 107 | 15 | 48 | suffix | 0.97 |  |  |
| Shimaore | [swb.py](swb.py) | swb | rules | 128 | 0 | 37 | off | 0.598 |  |  |
| Shina | [scl.py](scl.py) | scl | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Shinasha | [bwo.py](bwo.py) | bwo | rules | 8 | 0 | 18 | off | 0.68 |  |  |
| Shipibo-Conibo | [shp.py](shp.py) | shp | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Shona | [sna.py](sna.py) | sna | rules | 25 | 0 | 119 | off | 0.868 |  |  |
| Shor | [cjs.py](cjs.py) | cjs | rules | 23 | 8 | 165 | off | 0.967 |  |  |
| Shuar | [jiv.py](jiv.py) | jiv | rules | 31 | 30 | 268 | off | 0.438 |  |  |
| Shughni | [sgh.py](sgh.py) | sgh | rules | 13 | 11 | 63 | off | 0.979 |  |  |
| Shupamem | [bax.py](bax.py) | bax | rules | 14 | 0 | 4 | off | 1.0 |  |  |
| shx | [shx.py](shx.py) | shx | rules | 19 | 1 | 23 | off | 1.0 |  |  |
| Siar | [gdd.py](gdd.py) | gdd | rules | 17 | 0 | 6 | off | 1.0 |  |  |
| Siar-Lak | [sjr.py](sjr.py) | sjr | rules | 13 | 0 | 22 | off | 0.943 |  |  |
| Sicilian | [scn.py](scn.py) | scn | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Sidaama | [sid.py](sid.py) | sid | rules | 55 | 28 | 43 | suffix | 0.762 |  |  |
| Silesian | [szl.py](szl.py) | szl | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Silozi | [loz.py](loz.py) | loz | rules | 1 | 0 | 4 | off |  |  |  |
| Sinaugoro | [snc.py](snc.py) | snc | rules | 3 | 5 | 0 | off |  |  |  |
| Sindarin | [sjn.py](sjn.py) | sjn | rules | 37 | 23 | 83 | off | 0.988 |  |  |
| Sindhi | [snd.py](snd.py) | snd | rules | 23 | 5 | 37 | off | 0.837 | 0.755 (0.755) |  |
| Sinhala | [sin.py](sin.py) | sin | rules | 195 | 34 | 245 | suffix | 0.717 | 0.605 (0.763) |  |
| Sinte Manush Romani (Auvergne dialect) | [rmo.py](rmo.py) | rmo | rules | 7 | 14 | 47 | off | 1.0 |  |  |
| Siriano | [sri.py](sri.py) | sri | rules | 26 | 6 | 8 | suffix | 0.98 |  |  |
| Skolt Saami | [sms.py](sms.py) | sms | rules | 35 | 33 | 297 | off | 0.922 | 0.574 (0.5) |  |
| Skou | [skv.py](skv.py) | skv | rules | 8 | 0 | 15 | off | 0.659 |  |  |
| Slavic | [sla.py](sla.py) | sla | rules | 1 | 0 | 11 | off | 1.0 |  |  |
| Slavomolisano | [svm.py](svm.py) | svm | seeds | 8 | 2 | 1 | off |  |  | 0.0 |
| Slovak | [slk.py](slk.py) | slk | rules | 48 | 16 | 134 | off | 0.914 | 0.448 (0.479) |  |
| Slovene | [slv.py](slv.py) | slv | rules | 15 | 3 | 45 | suffix | 1.0 | 0.453 (0.453) |  |
| Sogdian | [sog.py](sog.py) | sog | rules | 39 | 14 | 85 | off | 0.83 |  |  |
| Somali | [som.py](som.py) | som | rules | 137 | 20 | 259 | off | 0.587 |  |  |
| Soqotri | [sqt.py](sqt.py) | sqt | rules | 5 | 0 | 22 | off | 0.926 |  |  |
| Sougb | [mnx.py](mnx.py) | mnx | rules | 23 | 5 | 70 | off | 1.0 |  |  |
| South Efate | [erk.py](erk.py) | erk | rules | 3 | 2 | 2 | off | 1.0 |  |  |
| South Estonian | [vro.py](vro.py) | vro | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| South Levantine Arabic | [ajp.py](ajp.py) | ajp | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| South Saami | [sma.py](sma.py) | sma | seeds | 8 | 3 | 0 | off |  |  | 0.0 |
| South Slavey | [xsl.py](xsl.py) | xsl | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| South Sudanese Creole Arabic | [pga.py](pga.py) | pga | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| South-West Tanna | [nwi.py](nwi.py) | nwi | rules | 1 | 0 | 0 | off | 1.0 |  |  |
| Southeastern Nochixtlán Mixtec | [mxy.py](mxy.py) | mxy | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Southeastern Tepehuan | [stp.py](stp.py) | stp | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Southern Altai | [alt.py](alt.py) | alt | seeds | 8 | 3 | 1 | off |  |  | 0.0 |
| Southern Kurdish | [sdh.py](sdh.py) | sdh | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Southern Sotho | [sot.py](sot.py) | sot | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Southern Unami Delaware | [unm.py](unm.py) | unm | rules | 24 | 2 | 36 | off | 0.745 |  |  |
| Southern Yukaghir | [yux.py](yux.py) | yux | seeds | 8 | 1 | 4 | off |  |  | 0.0 |
| Southwestern Dinka | [dik.py](dik.py) | dik | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Spanish | [spa.py](spa.py) | spa | rules | 111 | 258 | 761 | suffix | 0.974 | 0.524 (0.639) |  |
| Squamish | [squ.py](squ.py) | squ | rules | 4 | 0 | 9 | off | 1.0 |  |  |
| Sre (Koho) | [kpm.py](kpm.py) | kpm | rules | 7 | 0 | 2 | off | 1.0 |  |  |
| Stieng | [stt.py](stt.py) | stt | rules | 1 | 0 | 6 | off | 1.0 |  |  |
| str | [str.py](str.py) | str | seeds | 1 | 0 | 8 | off |  |  |  |
| Sukur | [syk.py](syk.py) | syk | rules | 20 | 0 | 28 | off | 0.8 |  |  |
| Sula | [szn.py](szn.py) | szn | rules | 7 | 0 | 0 | off | 1.0 |  |  |
| Sumerian | [sux.py](sux.py) | sux | rules | 12 | 0 | 48 | off | 0.982 |  |  |
| Sunwar | [suz.py](suz.py) | suz | rules | 17 | 1 | 11 | off | 1.0 |  |  |
| Supyire | [spp.py](spp.py) | spp | rules | 27 | 1 | 26 | off | 0.982 |  |  |
| Sur | [tdl.py](tdl.py) | tdl | rules | 31 | 3 | 49 | off | 0.925 |  |  |
| Suruí (Paiter) | [sru.py](sru.py) | sru | rules | 5 | 0 | 5 | off | 1.0 |  |  |
| Svan | [sva.py](sva.py) | sva | rules | 11 | 4 | 32 | off | 1.0 |  |  |
| Swahili | [swh.py](swh.py) | swh | rules | 11 | 3 | 35 | off | 0.919 |  |  |
| Swati | [ssw.py](ssw.py) | ssw | rules | 3 | 0 | 12 | off | 1.0 |  |  |
| Swatow | [nan.py](nan.py) | nan | rules | 4 | 0 | 0 | off | 1.0 |  |  |
| Swedish | [swe.py](swe.py) | swe | rules | 180 | 43 | 180 | off | 0.968 |  |  |
| Sylheti | [syl.py](syl.py) | syl | seeds | 8 | 2 | 2 | off |  |  |  |
| Sölrung North Frisian | [frr.py](frr.py) | frr | rules | 51 | 46 | 132 | suffix | 0.997 |  |  |
| Taba | [mky.py](mky.py) | mky | rules | 3 | 0 | 9 | off | 1.0 |  |  |
| Tabarchino (Ligurian) | [lij.py](lij.py) | lij | rules | 78 | 24 | 302 | off | 0.82 | 0.614 (0.693) |  |
| Tabla (Tepera dialect) | [tnm.py](tnm.py) | tnm | rules | 19 | 28 | 69 | off | 1.0 |  |  |
| Tacana | [tna.py](tna.py) | tna | rules | 2 | 0 | 5 | off | 1.0 |  |  |
| Tachelhit | [shi.py](shi.py) | shi | rules | 26 | 11 | 144 | suffix | 0.599 |  |  |
| Tadaksahak | [dsq.py](dsq.py) | dsq | rules | 105 | 6 | 82 | suffix | 1.0 |  |  |
| Tagabawa | [bgs.py](bgs.py) | bgs | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Tagalog | [tgl.py](tgl.py) | tgl | rules | 48 | 1 | 90 | off | 0.963 |  |  |
| Tagdal | [tda.py](tda.py) | tda | rules | 185 | 17 | 158 | off | 0.938 |  |  |
| Tahitian | [tah.py](tah.py) | tah | rules | 6 | 0 | 8 | off | 1.0 |  |  |
| Tahltan | [tht.py](tht.py) | tht | rules | 7 | 0 | 42 | off | 0.92 |  |  |
| Tajik | [tgk.py](tgk.py) | tgk | rules | 2 | 0 | 16 | off | 1.0 |  |  |
| Tajio | [tdj.py](tdj.py) | tdj | rules | 7 | 0 | 5 | off | 0.545 |  |  |
| Takelma | [tkm.py](tkm.py) | tkm | rules | 36 | 0 | 91 | off | 0.685 |  |  |
| Takuu | [nho.py](nho.py) | nho | rules | 33 | 0 | 46 | off | 0.966 |  |  |
| Tamambo | [mla.py](mla.py) | mla | rules | 3 | 0 | 14 | off | 0.944 |  |  |
| Tamasheq | [taq.py](taq.py) | taq | rules | 99 | 0 | 75 | off | 0.564 |  |  |
| Tamasheq | [thv.py](thv.py) | thv | rules | 2 | 0 | 19 | off | 1.0 |  |  |
| Tamazight (Central Atlas) | [tzm.py](tzm.py) | tzm | rules | 25 | 1 | 60 | off | 0.511 |  |  |
| Tambora | [xxt.py](xxt.py) | xxt | rules | 23 | 1 | 19 | suffix | 1.0 |  |  |
| Tamil | [tam.py](tam.py) | tam | rules | 17 | 7 | 46 | off | 0.94 | 0.077 (0.077) |  |
| Tangut | [txg.py](txg.py) | txg | rules | 4 | 0 | 0 | off |  | 1.0 (1.0) |  |
| Taos Northern Tiwa | [twf.py](twf.py) | twf | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Tapiete | [tpj.py](tpj.py) | tpj | rules | 4 | 0 | 7 | off | 1.0 |  |  |
| Tarahumara | [tac.py](tac.py) | tac | rules | 4 | 0 | 8 | off | 1.0 |  |  |
| Tarifiyt-Beni-Iznasen-Eastern Middle Atlas Berber | [rif.py](rif.py) | rif | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Tat (North Azerbaijani) | [ttt.py](ttt.py) | ttt | rules | 24 | 2 | 23 | suffix | 0.671 |  |  |
| Tatar | [tat.py](tat.py) | tat | seeds | 8 | 3 | 1 | off |  |  | 0.0 |
| Tausug | [tsg.py](tsg.py) | tsg | rules | 40 | 0 | 90 | off | 0.863 |  |  |
| Tawala | [tbo.py](tbo.py) | tbo | rules | 22 | 1 | 50 | off | 0.976 |  |  |
| Tebul Ure (Dogon) | [dtu.py](dtu.py) | dtu | rules | 47 | 7 | 20 | off | 0.946 |  |  |
| Tehuelche (Aonik'enk) | [teh.py](teh.py) | teh | rules | 2 | 1 | 4 | off | 1.0 |  |  |
| Teiwa | [twe.py](twe.py) | twe | rules | 7 | 0 | 31 | off | 1.0 |  |  |
| Teke-Tyee | [tyx.py](tyx.py) | tyx | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Teko | [eme.py](eme.py) | eme | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Telugu | [tel.py](tel.py) | tel | rules | 41 | 33 | 189 | suffix | 0.904 | 0.0 (0.0) |  |
| Temiar | [tea.py](tea.py) | tea | rules | 28 | 0 | 44 | off | 0.957 |  |  |
| Temne | [bcg.py](bcg.py) | bcg | rules | 65 | 0 | 224 | off | 1.0 |  |  |
| Teop | [tio.py](tio.py) | tio | rules | 4 | 0 | 7 | off | 0.917 |  |  |
| Tera | [ttr.py](ttr.py) | ttr | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Ternate | [tft.py](tft.py) | tft | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ternate Malay | [max.py](max.py) | max | rules | 10 | 0 | 0 | off | 1.0 |  |  |
| Tetelcingo Nahuatl | [nhg.py](nhg.py) | nhg | seeds | 8 | 3 | 2 | off |  |  | 0.0 |
| Tetum | [tet.py](tet.py) | tet | rules | 4 | 0 | 1 | off | 1.0 |  |  |
| Tetun | [tdt.py](tdt.py) | tdt | rules | 6 | 0 | 0 | off | 1.0 |  |  |
| Thado Chin | [tcz.py](tcz.py) | tcz | rules | 16 | 5 | 26 | off | 1.0 |  |  |
| Thai | [tha.py](tha.py) | tha | rules | 7 | 0 | 7 | off | 1.0 | 1.0 (1.0) |  |
| Thangmi | [thf.py](thf.py) | thf | rules | 3 | 1 | 15 | off | 1.0 |  |  |
| Thulung Rai | [tdh.py](tdh.py) | tdh | rules | 45 | 29 | 38 | suffix | 0.87 |  |  |
| thx | [thx.py](thx.py) | thx | rules | 2 | 1 | 5 | off | 1.0 |  |  |
| Tibetan (Old) | [bod.py](bod.py) | bod | rules | 15 | 1 | 7 | off | 1.0 |  |  |
| Tigre | [tig.py](tig.py) | tig | rules | 187 | 17 | 247 | off | 0.677 |  |  |
| Tigrinya | [tir.py](tir.py) | tir | rules | 32 | 2 | 138 | off | 0.899 | 0.726 (0.726) |  |
| Tikuna | [tca.py](tca.py) | tca | rules | 3 | 0 | 6 | off |  |  |  |
| Tillamook | [til.py](til.py) | til | rules | 2 | 0 | 6 | off | 1.0 |  |  |
| Timucua | [tjm.py](tjm.py) | tjm | rules | 1 | 0 | 1 | off | 1.0 |  |  |
| Tindal Dusun | [dtp.py](dtp.py) | dtp | rules | 7 | 0 | 11 | off | 1.0 |  |  |
| Tinrin | [cir.py](cir.py) | cir | rules | 8 | 0 | 21 | off | 1.0 |  |  |
| Tiranige | [tde.py](tde.py) | tde | rules | 24 | 4 | 10 | off | 0.333 |  |  |
| Tirax | [mme.py](mme.py) | mme | rules | 2 | 5 | 2 | off | 1.0 |  |  |
| Tirmaga | [suq.py](suq.py) | suq | rules | 21 | 4 | 15 | suffix | 1.0 |  |  |
| Titan | [ttv.py](ttv.py) | ttv | rules | 2 | 1 | 15 | off | 1.0 |  |  |
| Tiwi | [tiw.py](tiw.py) | tiw | rules | 12 | 5 | 35 | off | 1.0 |  |  |
| Tjwao | [hio.py](hio.py) | hio | rules | 2 | 0 | 27 | off | 0.727 |  |  |
| Tlaxcala-Puebla-Central Nahuatl | [nhn.py](nhn.py) | nhn | seeds | 8 | 1 | 3 | off |  |  | 0.0 |
| Tlingit | [tli.py](tli.py) | tli | rules | 19 | 0 | 5 | off | 0.833 |  |  |
| Toba | [tob.py](tob.py) | tob | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Tocharian | [txb.py](txb.py) | txb | rules | 90 | 13 | 152 | off | 0.557 |  |  |
| Togo-Teŋukan (Dogon) | [dtk.py](dtk.py) | dtk | rules | 8 | 0 | 37 | off | 0.87 |  |  |
| Tojolabal | [toj.py](toj.py) | toj | rules | 3 | 0 | 7 | off | 1.0 |  |  |
| Tok Pisin | [tpi.py](tpi.py) | tpi | rules | 4 | 0 | 13 | off | 0.875 |  |  |
| Tokano | [zuh.py](zuh.py) | zuh | rules | 5 | 2 | 13 | off | 0.925 |  |  |
| Tokelau | [tkl.py](tkl.py) | tkl | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Tolomako | [tlm.py](tlm.py) | tlm | rules | 2 | 0 | 4 | off | 1.0 |  |  |
| Tommo So | [dto.py](dto.py) | dto | rules | 19 | 9 | 45 | off | 1.0 |  |  |
| Tondano | [tdn.py](tdn.py) | tdn | rules | 3 | 0 | 11 | off | 1.0 |  |  |
| Tonga (Nyasa) | [tog.py](tog.py) | tog | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Tonga (Zambia) | [toi.py](toi.py) | toi | rules | 16 | 0 | 14 | off | 0.947 |  |  |
| Tonkawa | [tqw.py](tqw.py) | tqw | rules | 9 | 3 | 58 | off | 1.0 |  |  |
| Tooro | [ttj.py](ttj.py) | ttj | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Toqabaqita | [mlu.py](mlu.py) | mlu | rules | 3 | 0 | 4 | off | 1.0 |  |  |
| Toro Tegu Dogon | [dtt.py](dtt.py) | dtt | rules | 66 | 8 | 44 | suffix | 0.963 |  |  |
| Torwali | [trw.py](trw.py) | trw | rules | 32 | 9 | 57 | off | 0.873 |  |  |
| tou | [tou.py](tou.py) | tou | rules | 83 | 16 | 95 | off | 1.0 |  |  |
| tpw | [tpw.py](tpw.py) | tpw | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Traveller Norwegian | [rmg.py](rmg.py) | rmg | seeds | 8 | 2 | 3 | off |  |  | 0.0 |
| Tripuri | [trp.py](trp.py) | trp | rules | 3 | 0 | 19 | off | 1.0 |  |  |
| Trique (Copala) | [trc.py](trc.py) | trc | rules | 28 | 1 | 29 | off | 1.0 |  |  |
| Tsakhur | [tkr.py](tkr.py) | tkr | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Tsakonian | [tsd.py](tsd.py) | tsd | seeds | 8 | 2 | 3 | off |  |  | 0.0 |
| Tsamakko | [tsb.py](tsb.py) | tsb | rules | 65 | 29 | 54 | suffix | 1.0 |  |  |
| Tshangla | [tsj.py](tsj.py) | tsj | rules | 17 | 11 | 28 | off | 0.965 |  |  |
| Tswana | [tsn.py](tsn.py) | tsn | rules | 22 | 0 | 26 | off | 0.86 | 0.548 (0.747) |  |
| Tucano | [tuo.py](tuo.py) | tuo | rules | 30 | 7 | 29 | off | 0.895 |  |  |
| Tugun | [tzn.py](tzn.py) | tzn | rules | 6 | 0 | 0 | off | 1.0 |  |  |
| Tuki | [bag.py](bag.py) | bag | rules | 4 | 0 | 9 | off | 1.0 |  |  |
| Tulu | [tcy.py](tcy.py) | tcy | rules | 18 | 21 | 40 | suffix | 1.0 |  |  |
| tum | [tum.py](tum.py) | tum | seeds | 1 | 0 | 8 | off |  |  | 0.0 |
| Tungag | [lcm.py](lcm.py) | lcm | rules | 3 | 0 | 25 | off | 0.75 |  |  |
| Tunica | [tun.py](tun.py) | tun | rules | 1 | 0 | 6 | off | 1.0 |  |  |
| Tunisian Arabic | [aeb.py](aeb.py) | aeb | rules | 27 | 0 | 19 | off | 0.8 |  |  |
| Tupinambá | [tpn.py](tpn.py) | tpn | rules | 3 | 0 | 12 | off | 1.0 | 0.382 (0.383) |  |
| Turka | [tuz.py](tuz.py) | tuz | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Turkish | [tur.py](tur.py) | tur | rules | 67 | 76 | 343 | off | 0.853 | 0.57 (0.581) |  |
| Turkmen | [tuk.py](tuk.py) | tuk | rules | 46 | 37 | 304 | off | 0.843 |  |  |
| Turoyo | [tru.py](tru.py) | tru | rules | 10 | 0 | 111 | off | 0.946 |  |  |
| Tutelo | [tta.py](tta.py) | tta | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Tutrugbu | [nyb.py](nyb.py) | nyb | rules | 1 | 0 | 1 | off | 1.0 |  |  |
| Tuvan | [tyv.py](tyv.py) | tyv | rules | 29 | 21 | 76 | suffix | 0.974 |  |  |
| Tuwuli | [bov.py](bov.py) | bov | rules | 2 | 0 | 11 | off | 1.0 |  |  |
| Tz'utujil | [tzj.py](tzj.py) | tzj | rules | 2 | 0 | 11 | off | 1.0 |  |  |
| Tzotzil | [tzo.py](tzo.py) | tzo | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ubykh | [uby.py](uby.py) | uby | rules | 6 | 0 | 19 | off | 0.75 |  |  |
| Udihe | [ude.py](ude.py) | ude | rules | 10 | 14 | 151 | off | 0.91 | 0.984 (0.992) |  |
| Udmurt | [udm.py](udm.py) | udm | rules | 21 | 38 | 94 | suffix | 0.836 |  |  |
| Ugaritic | [uga.py](uga.py) | uga | rules | 13 | 1 | 60 | off | 0.918 |  |  |
| Ughele | [uge.py](uge.py) | uge | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Ukrainian | [ukr.py](ukr.py) | ukr | rules | 19 | 4 | 114 | off | 1.0 | 0.497 (0.493) |  |
| Ulithian | [uli.py](uli.py) | uli | rules | 6 | 0 | 0 | off | 1.0 |  |  |
| Ulwa | [ulw.py](ulw.py) | ulw | rules | 28 | 7 | 43 | off | 0.723 |  |  |
| Umbindhamu | [umd.py](umd.py) | umd | rules | 3 | 0 | 6 | off | 0.889 |  |  |
| Umbu-Ungu | [ubu.py](ubu.py) | ubu | rules | 3 | 0 | 4 | off | 1.0 |  |  |
| Umbundu | [umb.py](umb.py) | umb | rules | 65 | 0 | 270 | off | 0.93 |  |  |
| Ume Saami | [sju.py](sju.py) | sju | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Unua | [onu.py](onu.py) | onu | rules | 26 | 2 | 50 | off | 0.957 |  |  |
| Upper Necaxa Totonac | [tku.py](tku.py) | tku | rules | 10 | 1 | 57 | off | 0.885 |  |  |
| Upper Sorbian | [hsb.py](hsb.py) | hsb | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Ura | [kjz.py](kjz.py) | kjz | rules | 3 | 0 | 8 | off | 1.0 |  |  |
| Urama | [kiw.py](kiw.py) | kiw | rules | 3 | 0 | 9 | off | 1.0 |  |  |
| Urarina | [ura.py](ura.py) | ura | rules | 13 | 2 | 9 | suffix | 0.938 |  |  |
| Urdu | [urd.py](urd.py) | urd | rules | 3 | 0 | 10 | off | 1.0 | 0.74 (0.74) |  |
| Urubú-Kaapor | [urb.py](urb.py) | urb | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Usarufa | [usa.py](usa.py) | usa | rules | 6 | 0 | 28 | off | 0.857 |  |  |
| Ute | [ute.py](ute.py) | ute | rules | 13 | 2 | 11 | suffix | 1.0 |  |  |
| Uyghur | [uig.py](uig.py) | uig | rules | 12 | 8 | 20 | off | 1.0 |  |  |
| Uzbek | [uzs.py](uzs.py) | uzs | rules | 16 | 11 | 23 | suffix | 1.0 |  |  |
| Vaeakau-Taumako | [piv.py](piv.py) | piv | rules | 1 | 0 | 8 | off | 1.0 |  |  |
| Vaghri | [vgr.py](vgr.py) | vgr | seeds | 8 | 2 | 0 | off |  |  |  |
| Vai | [vai.py](vai.py) | vai | rules | 2 | 0 | 9 | off | 1.0 |  |  |
| Vaiphei | [vap.py](vap.py) | vap | rules | 14 | 3 | 3 | off | 0.778 |  |  |
| Valencian | [cat.py](cat.py) | cat | rules | 166 | 244 | 693 | suffix | 0.956 | 0.751 (0.718) |  |
| Vamale | [mkt.py](mkt.py) | mkt | rules | 3 | 0 | 12 | off | 1.0 |  |  |
| Varli | [vav.py](vav.py) | vav | rules | 16 | 2 | 90 | off | 0.833 |  |  |
| Venetian | [vec.py](vec.py) | vec | rules | 35 | 26 | 83 | off | 0.799 |  |  |
| Veps | [vep.py](vep.py) | vep | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Vitu | [wiv.py](wiv.py) | wiv | rules | 28 | 11 | 7 | off | 1.0 |  |  |
| Vogul | [mns.py](mns.py) | mns | rules | 32 | 20 | 216 | off | 0.965 |  |  |
| Votic | [vot.py](vot.py) | vot | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| Vurës | [msn.py](msn.py) | msn | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| Wa | [wbl.py](wbl.py) | wbl | rules | 14 | 1 | 0 | off | 1.0 |  |  |
| Wadjiginy | [wdj.py](wdj.py) | wdj | rules | 23 | 1 | 143 | off | 1.0 |  |  |
| Wahgi | [wgi.py](wgi.py) | wgi | rules | 9 | 1 | 16 | off |  |  |  |
| Waimiri Atroari | [atr.py](atr.py) | atr | rules | 8 | 0 | 22 | off |  |  |  |
| Wala | [lgl.py](lgl.py) | lgl | rules | 7 | 1 | 7 | off | 0.938 |  |  |
| Walmajarri-Juwaliny | [wmt.py](wmt.py) | wmt | seeds | 8 | 2 | 1 | off |  |  | 0.0 |
| Wambaya | [wmb.py](wmb.py) | wmb | rules | 63 | 13 | 60 | suffix-keep-lemma-endings | 0.949 |  |  |
| Wambon | [wms.py](wms.py) | wms | rules | 5 | 0 | 23 | off | 1.0 |  |  |
| Wampanoag | [wam.py](wam.py) | wam | rules | 6 | 2 | 23 | off | 1.0 |  |  |
| Wampis | [hub.py](hub.py) | hub | rules | 21 | 2 | 29 | off | 0.875 |  |  |
| Wanano | [gvc.py](gvc.py) | gvc | rules | 11 | 6 | 2 | off | 1.0 |  |  |
| Wandala | [mfi.py](mfi.py) | mfi | rules | 11 | 1 | 11 | suffix | 1.0 |  |  |
| Waorani | [auc.py](auc.py) | auc | rules | 1 | 0 | 2 | off | 1.0 |  |  |
| Wappo | [wao.py](wao.py) | wao | rules | 10 | 8 | 28 | off | 0.792 |  |  |
| Warao | [wba.py](wba.py) | wba | rules | 8 | 0 | 3 | off | 0.9 |  |  |
| Warembori | [wsa.py](wsa.py) | wsa | rules | 8 | 1 | 36 | off | 1.0 |  |  |
| Wari' | [pav.py](pav.py) | pav | rules | 6 | 0 | 0 | off |  |  |  |
| Waris | [wrs.py](wrs.py) | wrs | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Warlmanpa | [wrl.py](wrl.py) | wrl | rules | 19 | 19 | 14 | suffix | 1.0 |  |  |
| Warlpiri | [wbp.py](wbp.py) | wbp | rules | 8 | 5 | 6 | off | 1.0 | 0.34 (0.336) |  |
| Warndarang | [wnd.py](wnd.py) | wnd | rules | 6 | 0 | 5 | off | 0.889 |  |  |
| Warrnambool | [gjm.py](gjm.py) | gjm | rules | 7 | 2 | 36 | off | 1.0 |  |  |
| Warrongo | [wrg.py](wrg.py) | wrg | rules | 33 | 18 | 42 | suffix-keep-lemma-endings | 1.0 |  |  |
| Washo | [was.py](was.py) | was | rules | 29 | 2 | 34 | off | 1.0 |  |  |
| Wathawurrung | [wth.py](wth.py) | wth | rules | 2 | 0 | 24 | off | 1.0 |  |  |
| Wauyai Maˈya; Batta | [wuy.py](wuy.py) | wuy | rules | 17 | 2 | 53 | off | 1.0 |  |  |
| Wayampi | [oym.py](oym.py) | oym | rules | 5 | 1 | 5 | off | 1.0 |  |  |
| Wayana | [way.py](way.py) | way | rules | 27 | 3 | 76 | suffix | 0.971 |  |  |
| Wayu | [vay.py](vay.py) | vay | rules | 7 | 0 | 28 | off | 1.0 |  |  |
| Wayuu | [guc.py](guc.py) | guc | rules | 15 | 0 | 52 | off | 0.887 |  |  |
| Welsh | [cym.py](cym.py) | cym | rules | 200 | 76 | 382 | off | 0.988 | 0.58 (0.624) |  |
| West Coast Bajau | [bdr.py](bdr.py) | bdr | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| West Frisian | [fry.py](fry.py) | fry | rules | 91 | 30 | 133 | off | 0.776 |  |  |
| West Greenlandic (Kalaallisut) | [kal.py](kal.py) | kal | rules | 7 | 0 | 48 | off | 1.0 |  |  |
| West Itelmen | [itl.py](itl.py) | itl | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| West Makian | [mqs.py](mqs.py) | mqs | rules | 4 | 0 | 17 | off | 0.952 |  |  |
| Western Abenaki | [abe.py](abe.py) | abe | seeds | 8 | 3 | 0 | off |  |  | 0.0 |
| Western Armenian | [hyw.py](hyw.py) | hyw | rules | 87 | 62 | 328 | suffix | 0.961 | 0.562 (0.533) |  |
| Western Bukidnon Manobo | [mbb.py](mbb.py) | mbb | rules | 19 | 0 | 15 | off | 0.848 |  |  |
| Western Flemish | [vls.py](vls.py) | vls | seeds | 8 | 3 | 1 | off |  |  | 0.0 |
| Western Highland Chatino | [ctp.py](ctp.py) | ctp | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Western Mari | [mrj.py](mrj.py) | mrj | seeds | 8 | 1 | 0 | off |  |  | 0.0 |
| Western Panjabi | [pnb.py](pnb.py) | pnb | rules | 44 | 1 | 72 | off | 0.822 |  |  |
| Western Subanon | [suc.py](suc.py) | suc | rules | 17 | 0 | 25 | off | 0.974 |  |  |
| Western Tamang | [tdg.py](tdg.py) | tdg | rules | 4 | 3 | 0 | off | 1.0 |  |  |
| Wichi | [mtc.py](mtc.py) | mtc | rules | 7 | 0 | 27 | off | 1.0 |  |  |
| Wichita | [wic.py](wic.py) | wic | rules | 12 | 1 | 10 | off | 0.762 |  |  |
| Winnebago | [win.py](win.py) | win | rules | 12 | 0 | 35 | off | 0.905 |  |  |
| Wirangu | [wgu.py](wgu.py) | wgu | rules | 2 | 1 | 5 | off | 1.0 |  |  |
| Wiru | [wiu.py](wiu.py) | wiu | rules | 6 | 13 | 9 | off | 0.976 |  |  |
| Witsuwit'en | [bcr.py](bcr.py) | bcr | rules | 33 | 0 | 17 | off | 0.621 |  |  |
| Wiyot | [wiy.py](wiy.py) | wiy | rules | 40 | 0 | 85 | off | 0.604 |  |  |
| wlm | [wlm.py](wlm.py) | wlm | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Woisika | [woi.py](woi.py) | woi | rules | 11 | 0 | 33 | off | 1.0 |  |  |
| Woisika | [wsk.py](wsk.py) | wsk | rules | 20 | 1 | 17 | off | 1.0 |  |  |
| Wolaytta | [wal.py](wal.py) | wal | rules | 7 | 2 | 34 | off | 1.0 |  |  |
| Woleaian | [woe.py](woe.py) | woe | rules | 8 | 0 | 12 | off | 1.0 |  |  |
| Wolof | [wol.py](wol.py) | wol | rules | 12 | 0 | 35 | off | 0.544 | 0.723 (0.718) |  |
| Woods Cree | [cwd.py](cwd.py) | cwd | rules | 69 | 7 | 68 | suffix | 0.732 |  |  |
| Wooi | [wbw.py](wbw.py) | wbw | rules | 17 | 4 | 87 | off | 1.0 |  |  |
| Wutung | [wut.py](wut.py) | wut | rules | 8 | 0 | 27 | off | 1.0 |  |  |
| Wuvulu-Aua | [wuv.py](wuv.py) | wuv | rules | 8 | 0 | 4 | off | 0.923 |  |  |
| Wymysorys | [wym.py](wym.py) | wym | rules | 84 | 16 | 90 | off | 0.944 |  |  |
| xaa | [xaa.py](xaa.py) | xaa | seeds | 2 | 3 | 2 | off |  |  | 0.0 |
| Xavante | [xav.py](xav.py) | xav | rules | 4 | 0 | 27 | off | 1.0 | 0.819 (0.818) |  |
| Xhosa | [xho.py](xho.py) | xho | rules | 14 | 0 | 85 | off | 0.709 |  |  |
| xib | [xib.py](xib.py) | xib | rules | 38 | 19 | 173 | off | 0.99 |  |  |
| Xibe | [sjo.py](sjo.py) | sjo | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| xnt | [xnt.py](xnt.py) | xnt | seeds | 8 | 1 | 6 | off |  |  | 0.0 |
| xpq | [xpq.py](xpq.py) | xpq | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| xqa | [xqa.py](xqa.py) | xqa | seeds | 8 | 0 | 8 | off |  |  |  |
| Yagaria | [ygr.py](ygr.py) | ygr | rules | 6 | 14 | 13 | off | 1.0 |  |  |
| Yakkha | [ybh.py](ybh.py) | ybh | rules | 3 | 0 | 44 | off | 1.0 |  |  |
| Yala | [yba.py](yba.py) | yba | rules | 4 | 0 | 8 | off | 1.0 |  |  |
| Yalarnnga | [ylr.py](ylr.py) | ylr | rules | 21 | 6 | 145 | off | 0.977 |  |  |
| Yali (Angguruk) | [yli.py](yli.py) | yli | rules | 4 | 0 | 25 | off | 1.0 |  |  |
| Yamdena | [jmd.py](jmd.py) | jmd | rules | 2 | 6 | 0 | off | 1.0 |  |  |
| Yami | [tao.py](tao.py) | tao | rules | 9 | 2 | 14 | off | 1.0 |  |  |
| Yaminahua | [yaa.py](yaa.py) | yaa | rules | 2 | 0 | 12 | off | 1.0 |  |  |
| Yana | [ynn.py](ynn.py) | ynn | rules | 1 | 0 | 5 | off | 1.0 |  |  |
| Yanesha' | [ame.py](ame.py) | ame | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Yankunytjatjara | [kdd.py](kdd.py) | kdd | rules | 13 | 5 | 34 | suffix | 1.0 |  |  |
| Yanyuwa | [jao.py](jao.py) | jao | rules | 18 | 4 | 16 | off | 1.0 |  |  |
| Yao | [yao.py](yao.py) | yao | rules | 17 | 0 | 0 | off | 1.0 |  |  |
| Yareba | [yrb.py](yrb.py) | yrb | rules | 3 | 0 | 4 | off | 0.778 |  |  |
| Yauyos Quechua | [qux.py](qux.py) | qux | rules | 4 | 1 | 26 | off | 1.0 |  |  |
| ybb | [ybb.py](ybb.py) | ybb | rules | 7 | 0 | 12 | off | 1.0 |  |  |
| Ye'kwana | [mch.py](mch.py) | mch | rules | 12 | 0 | 60 | off | 1.0 |  |  |
| Yelmek | [jel.py](jel.py) | jel | rules | 34 | 7 | 65 | suffix | 0.977 |  |  |
| Yemsa | [jnj.py](jnj.py) | jnj | rules | 27 | 25 | 285 | off | 0.966 |  |  |
| Yeri | [yev.py](yev.py) | yev | rules | 21 | 7 | 5 | suffix | 0.976 |  |  |
| Yiddish | [ydd.py](ydd.py) | ydd | rules | 65 | 13 | 118 | off | 0.984 |  |  |
| Yidiny | [yii.py](yii.py) | yii | rules | 32 | 2 | 117 | off | 0.921 |  |  |
| Yimas | [yee.py](yee.py) | yee | rules | 57 | 14 | 51 | suffix-keep-lemma-endings | 0.987 |  |  |
| Yindjibarndi | [yij.py](yij.py) | yij | rules | 6 | 2 | 52 | off | 1.0 |  |  |
| Yoloxochitl Mixtec | [xty.py](xty.py) | xty | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Yonaguni | [yoi.py](yoi.py) | yoi | rules | 15 | 0 | 33 | off | 1.0 |  |  |
| Yorta Yorta | [xyy.py](xyy.py) | xyy | rules | 42 | 7 | 71 | off | 0.908 |  |  |
| Yoruba | [yor.py](yor.py) | yor | rules | 3 | 0 | 7 | off | 0.714 | 0.978 (0.989) |  |
| Yucatec Maya | [yua.py](yua.py) | yua | rules | 31 | 15 | 29 | suffix | 0.99 |  |  |
| Yuchi | [yuc.py](yuc.py) | yuc | rules | 27 | 0 | 144 | off | 0.875 |  |  |
| Yukaghir | [ykg.py](ykg.py) | ykg | rules | 2 | 0 | 2 | off | 1.0 |  |  |
| Yuki | [yuk.py](yuk.py) | yuk | rules | 9 | 2 | 23 | off | 0.691 |  |  |
| Yurakaré | [yuz.py](yuz.py) | yuz | rules | 24 | 0 | 50 | off | 0.844 |  |  |
| Yurok | [yur.py](yur.py) | yur | rules | 95 | 21 | 164 | off | 0.984 |  |  |
| Yuwan | [ams.py](ams.py) | ams | rules | 4 | 3 | 2 | off | 0.917 |  |  |
| Zaar | [say.py](say.py) | say | rules | 20 | 0 | 56 | off | 0.807 | 0.537 (0.547) |  |
| Zacatepec Chatino | [ctz.py](ctz.py) | ctz | rules | 5 | 0 | 1 | off | 1.0 |  |  |
| Zacatlán-Ahuacatlán-Tepetzintla Nahuatl | [nhi.py](nhi.py) | nhi | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Zapotec (Isthmus) | [zai.py](zai.py) | zai | rules | 5 | 0 | 27 | off | 1.0 |  |  |
| Zapoteco de Comaltepec | [zpc.py](zpc.py) | zpc | rules | 9 | 0 | 39 | off | 0.833 |  |  |
| Zapoteco de Mixtepec | [zpm.py](zpm.py) | zpm | rules | 14 | 0 | 24 | off | 1.0 |  |  |
| Zarma-Kaado | [dje.py](dje.py) | dje | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| Zay | [zwa.py](zwa.py) | zwa | rules | 21 | 3 | 44 | off | 0.778 |  |  |
| Zayse | [zay.py](zay.py) | zay | rules | 38 | 5 | 28 | off | 0.507 |  |  |
| Zazaki | [kiu.py](kiu.py) | kiu | rules | 19 | 8 | 54 | off | 0.959 |  |  |
| Zenaga | [zen.py](zen.py) | zen | rules | 2 | 0 | 16 | off | 1.0 |  |  |
| Zenzontepec Chatino | [czn.py](czn.py) | czn | seeds | 8 | 0 | 8 | off |  |  | 0.0 |
| zgh | [zgh.py](zgh.py) | zgh | seeds | 8 | 1 | 5 | off |  |  | 0.0 |
| Zialo | [zil.py](zil.py) | zil | rules | 1 | 0 | 3 | off | 1.0 |  |  |
| zsm | [zsm.py](zsm.py) | zsm | seeds | 7 | 0 | 8 | off |  |  | 0.0 |
| Zulu | [zul.py](zul.py) | zul | rules | 42 | 2 | 107 | off | 0.872 |  |  |
| Zuni | [zun.py](zun.py) | zun | rules | 48 | 11 | 72 | off | 0.78 |  |  |
