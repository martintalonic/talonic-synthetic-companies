"""File server (Serwer plików): Umowy (framework contracts, addenda with the rate card, storage contract,
subcontractor agreements), Cenniki (rate card per client and year, XLSX) and Reklamacje (claim files and register).

Contracts are in Polish; foreign clients get a two-column bilingual version (PL/DE or PL/EN). Signed versions are
scans with stamps and signatures; some unsigned drafts (.docx) sit next to them."""
import datetime as dt
import os
import random
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, PageBreak, Spacer, Table, TableStyle

from . import base as B
from .base import D, dd, dec, pl, d_pl, P, table, kv, fecha_larga, TStamp

FOLDER = "Archivos - Serwer plików"
SC = B.styles(9.2, "Times", "Times-B")
SS = B.styles(8.0, "Arial", "Arial-Bold")


def contract_of(cl):
    return next(u for u in B.UMOWY if u["client"] == cl and u["kind"] == "umowa_ramowa")


def addenda(cl):
    return [u for u in B.UMOWY if u["client"] == cl and u["kind"] == "aneks_cennik"]


def cennik(cl, year):
    return next(c for c in B.CEN if c["client"] == cl and c["year"] == str(year))


def client_signatory(cl):
    c = B.CUS[cl]
    r = B.R("signatory", cl)
    if c["country"] == "PL":
        return (r.choice(["Andrzej Kubiak", "Jolanta Malinowska", "Marek Woźniak", "Grażyna Sikorska", "Ryszard Pawlak",
                          "Bogusław Nowicki", "Elżbieta Kaczmarek"]),
                r.choice(["Prezes Zarządu", "Członek Zarządu", "Prokurent"]))
    return ({"DE": "Dr. Thomas Brandt", "NL": "Pieter van Dijk", "FR": "Laurent Girard", "IT": "Marco Bianchi"}[c["country"]],
            {"DE": "Geschäftsführer", "NL": "Directeur", "FR": "Directeur Général", "IT": "Amministratore Delegato"}[c["country"]])


# ------------------------------------------------------------------ clauses (PL / DE / EN)
def clauses(cl):
    c = B.CUS[cl]
    eur = c["country"] != "PL" or cl == "K10"
    cur = "EUR" if eur else "PLN"
    docs = c["term_basis"] == "documents"
    pay = c["pay_days"]
    term_pl = (f"{pay} dni od dnia otrzymania przez Zleceniodawcę prawidłowo wystawionej faktury wraz z oryginałem listu "
               f"przewozowego CMR potwierdzonego przez odbiorcę" if docs else f"{pay} dni od daty wystawienia faktury")
    term_en = (f"{pay} days from the Client's receipt of a correct invoice together with the original CMR consignment note "
               f"signed by the consignee" if docs else f"{pay} days from the invoice date")
    term_de = (f"{pay} Tage ab Eingang der ordnungsgemäßen Rechnung zusammen mit dem Original-CMR-Frachtbrief mit "
               f"Empfangsbestätigung" if docs else f"{pay} Tage ab Rechnungsdatum")
    wait = "40,00 EUR" if eur else "90,00 zł"
    stop = "50,00 EUR" if eur else "150,00 zł"
    fuel = c["code"] != "K12"
    L = []
    L.append(("§ 1. Przedmiot umowy", "§ 1. Subject of the agreement", "§ 1. Vertragsgegenstand",
              "1. Umowa określa zasady, na jakich Przewoźnik będzie wykonywał na zlecenie Zleceniodawcy przewozy drogowe "
              "towarów w ruchu krajowym i międzynarodowym, całopojazdowe (FTL) i częściowe (LTL), na podstawie "
              "jednostkowych zleceń.\n2. Umowa nie zobowiązuje Zleceniodawcy do zlecenia minimalnej liczby przewozów, a "
              "Przewoźnika do przyjęcia każdego zlecenia, z zastrzeżeniem § 3 ust. 3.",
              "1. This agreement sets out the terms on which the Carrier will perform road carriage of goods for the Client, "
              "domestic and international, full (FTL) and part loads (LTL), on the basis of individual transport orders.\n"
              "2. The Client is not obliged to order a minimum number of transports, nor the Carrier to accept every order, "
              "subject to § 3(3).",
              "1. Dieser Vertrag regelt die Bedingungen, zu denen der Frachtführer im Auftrag des Auftraggebers "
              "Straßengütertransporte im nationalen und internationalen Verkehr (Komplett- und Teilladungen) auf Grundlage "
              "einzelner Transportaufträge durchführt.\n2. Der Auftraggeber ist nicht verpflichtet, eine Mindestanzahl von "
              "Transporten zu beauftragen; der Frachtführer ist vorbehaltlich § 3 Abs. 3 nicht verpflichtet, jeden Auftrag "
              "anzunehmen."))
    L.append(("§ 2. Podstawa prawna", "§ 2. Applicable rules", "§ 2. Rechtsgrundlagen",
              "Do przewozów międzynarodowych stosuje się Konwencję o umowie międzynarodowego przewozu drogowego towarów "
              "(CMR) sporządzoną w Genewie 19 maja 1956 r., a do przewozów krajowych – ustawę z dnia 15 listopada 1984 r. "
              "Prawo przewozowe. W sprawach nieuregulowanych stosuje się przepisy Kodeksu cywilnego.",
              "International carriage is governed by the Convention on the Contract for the International Carriage of Goods "
              "by Road (CMR), Geneva, 19 May 1956; domestic carriage by the Polish Transport Law of 15 November 1984. Matters "
              "not covered are governed by the Polish Civil Code.",
              "Für internationale Beförderungen gilt das Übereinkommen über den Beförderungsvertrag im internationalen "
              "Straßengüterverkehr (CMR) vom 19. Mai 1956, für innerpolnische Beförderungen das polnische Transportgesetz "
              "vom 15. November 1984. Im Übrigen gilt das polnische Zivilgesetzbuch."))
    L.append(("§ 3. Zlecenia", "§ 3. Orders", "§ 3. Aufträge",
              "1. Zlecenie przekazywane jest w formie elektronicznej (e-mail na adres spedycja@wislotrans-poznan.pl, portal "
              "lub plik z systemu Zleceniodawcy) najpóźniej do godz. 14:00 dnia poprzedzającego załadunek i zawiera co "
              "najmniej: miejsce i termin (awizację) załadunku i rozładunku, rodzaj towaru, liczbę palet, wagę brutto, "
              "wymagania co do temperatury oraz numer referencyjny Zleceniodawcy.\n2. Przewoźnik potwierdza przyjęcie "
              "zlecenia w ciągu 2 godzin, podając numer rejestracyjny pojazdu i dane kierowcy.\n3. Przewoźnik może powierzyć "
              "wykonanie przewozu podwykonawcy, pozostając odpowiedzialnym za jego działania jak za własne.",
              "1. Orders are sent electronically (e-mail to spedycja@wislotrans-poznan.pl, portal or a file from the Client's "
              "system) by 14:00 on the day before loading and state at least: place and time slot of loading and unloading, "
              "goods, number of pallets, gross weight, temperature requirements and the Client's reference.\n2. The Carrier "
              "confirms the order within 2 hours, giving the vehicle registration and the driver.\n3. The Carrier may "
              "subcontract a transport and remains liable for the subcontractor as for itself.",
              "1. Aufträge werden elektronisch (E-Mail an spedycja@wislotrans-poznan.pl, Portal oder Datei aus dem System des "
              "Auftraggebers) bis 14:00 Uhr des Vortages der Beladung erteilt und enthalten mindestens: Ort und Zeitfenster "
              "der Be- und Entladung, Ware, Palettenanzahl, Bruttogewicht, Temperaturvorgaben und die Referenz des "
              "Auftraggebers.\n2. Der Frachtführer bestätigt den Auftrag innerhalb von 2 Stunden unter Angabe des "
              "Kennzeichens und des Fahrers.\n3. Der Frachtführer darf Unterfrachtführer einsetzen und haftet für diese wie "
              "für eigenes Handeln."))
    L.append(("§ 4. Obowiązki Przewoźnika", "§ 4. Carrier's obligations", "§ 4. Pflichten des Frachtführers",
              "1. Przewoźnik podstawia sprawny technicznie zestaw (ciągnik siodłowy z naczepą 13,6 m, 33 palety EUR"
              + (", naczepa chłodnicza z rejestratorem temperatury" if cl == "K03" else "") + ") z ważnym przeglądem "
              "technicznym i ubezpieczeniem OC.\n2. Kierowcy posiadają wymagane uprawnienia, świadectwo kwalifikacji, "
              "aktualne badania lekarskie i psychologiczne oraz kartę kierowcy.\n3. Przewoźnik posiada ubezpieczenie OC "
              "przewoźnika drogowego (OCP) z sumą gwarancyjną nie niższą niż 300 000 EUR na zdarzenie.\n4. Pojazdy są "
              "wyposażone w system GPS; Przewoźnik udostępnia na żądanie informację o położeniu pojazdu.\n5. W przewozach "
              "międzynarodowych Przewoźnik przestrzega przepisów pakietu mobilności (rozporządzenie (UE) 2020/1054, "
              "dyrektywa (UE) 2020/1057): przewozy dwustronne są zwolnione z delegowania; dla przewozów typu cross-trade i "
              "kabotażu Przewoźnik składa deklaracje delegowania w systemie IMI i przestrzega limitów kabotażu oraz "
              "obowiązku powrotu pojazdu do bazy co 8 tygodni.",
              "1. The Carrier provides a roadworthy unit (tractor with a 13.6 m semi-trailer, 33 EUR pallets"
              + (", reefer with a temperature recorder" if cl == "K03" else "") + ") with a valid technical inspection and "
              "motor liability insurance.\n2. Drivers hold the required licences, certificate of professional competence, "
              "valid medical and psychological examinations and a driver card.\n3. The Carrier holds carrier's liability "
              "insurance (OCP) of at least EUR 300,000 per event.\n4. Vehicles have GPS tracking; the Carrier gives the "
              "vehicle position on request.\n5. In international transport the Carrier complies with the EU Mobility "
              "Package (Regulation (EU) 2020/1054, Directive (EU) 2020/1057): bilateral operations are exempt from posting; "
              "for cross-trade and cabotage the Carrier files posting declarations in IMI and respects the cabotage limits "
              "and the return of the vehicle to its base every 8 weeks.",
              "1. Der Frachtführer stellt ein technisch einwandfreies Fahrzeug (Sattelzugmaschine mit 13,6-m-Auflieger, 33 "
              "EUR-Paletten) mit gültiger Hauptuntersuchung und Kfz-Haftpflicht.\n2. Die Fahrer verfügen über die "
              "erforderlichen Fahrerlaubnisse, Berufskraftfahrerqualifikation, gültige ärztliche Untersuchungen und eine "
              "Fahrerkarte.\n3. Der Frachtführer unterhält eine Verkehrshaftungsversicherung (OCP) mit einer Deckungssumme "
              "von mindestens 300.000 EUR je Schadenfall.\n4. Die Fahrzeuge sind GPS-geortet; der Standort wird auf Anfrage "
              "mitgeteilt.\n5. Im internationalen Verkehr beachtet der Frachtführer das EU-Mobilitätspaket (VO (EU) "
              "2020/1054, RL (EU) 2020/1057): bilaterale Beförderungen sind von der Entsendung ausgenommen; für Cross-Trade "
              "und Kabotage werden Entsendeerklärungen im IMI abgegeben, die Kabotagegrenzen und die Rückkehr des "
              "Fahrzeugs alle 8 Wochen eingehalten."))
    L.append(("§ 5. Obowiązki Zleceniodawcy", "§ 5. Client's obligations", "§ 5. Pflichten des Auftraggebers",
              "1. Zleceniodawca zapewnia załadunek i rozładunek (także u odbiorców) w czasie nie dłuższym niż 2 godziny od "
              "przyjazdu pojazdu w awizowanym terminie (czas wolny).\n2. Zleceniodawca odpowiada za prawidłowe "
              "rozmieszczenie i zabezpieczenie ładunku, jeżeli załadunek wykonuje jego personel, oraz za dokumenty "
              "towarzyszące przesyłce.\n3. Zleceniodawca przekazuje listy przewozowe CMR wypełnione w polach 1–15.",
              "1. The Client ensures loading and unloading (also at consignees) within 2 hours of the vehicle's arrival at "
              "the booked slot (free time).\n2. The Client is responsible for stowage and securing of the load when loaded "
              "by its staff, and for the accompanying documents.\n3. The Client provides CMR notes completed in boxes 1–15.",
              "1. Der Auftraggeber sorgt für Be- und Entladung (auch beim Empfänger) innerhalb von 2 Stunden ab Ankunft im "
              "avisierten Zeitfenster (freie Standzeit).\n2. Der Auftraggeber haftet für Verladung und Ladungssicherung, "
              "sofern sein Personal verlädt, sowie für die Begleitpapiere.\n3. Der Auftraggeber stellt CMR-Frachtbriefe mit "
              "ausgefüllten Feldern 1–15 bereit."))
    fuel_pl = ("2. Do frachtu dolicza się dopłatę paliwową obliczaną dla każdego miesiąca załadunku według wzoru: "
               "D = (I − I₀) / I₀ × U × 100%, gdzie I – średnia miesięczna hurtowa cena oleju napędowego netto (zł/l) z "
               "miesiąca poprzedzającego miesiąc załadunku, I₀ – cena bazowa określona w Cenniku, U – udział kosztu paliwa "
               "we frachcie określony w Cenniku. Dopłatę zaokrągla się do 0,1 punktu procentowego; przy I ≤ I₀ dopłata "
               "wynosi 0%." if fuel else "2. Ceny w Cenniku obejmują koszt paliwa; dopłata paliwowa nie przysługuje.")
    fuel_en = ("2. A fuel surcharge is added to the freight for each loading month: S = (I − I₀) / I₀ × U × 100%, where I "
               "is the average monthly wholesale diesel price, net (PLN/l), of the month before the loading month, I₀ the "
               "base price in the Rate Card and U the share of fuel in the freight set in the Rate Card. The surcharge is "
               "rounded to 0.1 percentage point; if I ≤ I₀ it is 0%." if fuel else
               "2. Rate Card prices include fuel; no fuel surcharge applies.")
    fuel_de = ("2. Auf die Fracht wird je Verlademonat ein Dieselzuschlag erhoben: Z = (I − I₀) / I₀ × U × 100 %, wobei I "
               "der durchschnittliche monatliche Großhandelspreis für Diesel netto (PLN/l) des Vormonats der Verladung, I₀ "
               "der Basispreis laut Preisliste und U der Kraftstoffanteil an der Fracht laut Preisliste ist. Der Zuschlag "
               "wird auf 0,1 Prozentpunkte gerundet; bei I ≤ I₀ beträgt er 0 %.")
    L.append(("§ 6. Wynagrodzenie", "§ 6. Remuneration", "§ 6. Vergütung",
              f"1. Wynagrodzenie za przewóz (fracht) ustala się według Cennika stanowiącego Załącznik nr 1, w {cur} netto "
              "za relację, zmienianego aneksem.\n" + fuel_pl + f"\n3. Za każdą pełną godzinę postoju ponad czas wolny, o "
              f"którym mowa w § 5 ust. 1, Przewoźnikowi przysługuje {wait} netto, na podstawie zapisów GPS lub potwierdzenia "
              f"w CMR.\n4. Za każdy dodatkowy punkt załadunku lub rozładunku przysługuje {stop} netto.\n5. Do wynagrodzenia "
              "dolicza się podatek VAT według obowiązujących przepisów.",
              f"1. The freight is set per lane in the Rate Card (Annex 1), in {cur} net, amended by addendum.\n" + fuel_en +
              f"\n3. For each full hour of waiting beyond the free time of § 5(1) the Carrier is entitled to {wait} net, "
              f"based on GPS records or a confirmation on the CMR.\n4. Each additional loading or unloading point is "
              f"charged {stop} net.\n5. VAT is added where applicable (reverse charge for services to EU businesses).",
              f"1. Die Fracht ergibt sich je Relation aus der Preisliste (Anlage 1), in {cur} netto, Änderungen per "
              "Nachtrag.\n" + fuel_de + f"\n3. Für jede volle Stunde Standzeit über die freie Standzeit gemäß § 5 Abs. 1 "
              f"hinaus erhält der Frachtführer {wait} netto, auf Grundlage der GPS-Daten oder einer Bestätigung im CMR.\n"
              f"4. Jede zusätzliche Be- oder Entladestelle wird mit {stop} netto berechnet.\n5. Die Umsatzsteuer schuldet "
              "der Leistungsempfänger (Reverse Charge)."))
    L.append(("§ 7. Fakturowanie i płatności", "§ 7. Invoicing and payment", "§ 7. Rechnungsstellung und Zahlung",
              "1. Przewoźnik wystawia faktury w Krajowym Systemie e-Faktur (KSeF) " +
              ({"half_month": "zbiorczo dwa razy w miesiącu (za okresy 1–15 i 16–ostatni dzień miesiąca)",
                "month": "zbiorczo raz w miesiącu", "order": "odrębnie dla każdego zlecenia"}[c["invoicing"]]) +
              ", a ich wizualizację przesyła na adres e-mail wskazany przez Zleceniodawcę.\n"
              f"2. Termin płatności wynosi {term_pl}.\n3. Faktury w EUR zawierają przeliczenie na złote według średniego "
              "kursu NBP z ostatniego dnia roboczego poprzedzającego dzień wystawienia faktury.\n4. W razie opóźnienia "
              "Przewoźnikowi przysługują odsetki ustawowe za opóźnienie w transakcjach handlowych oraz rekompensata, o "
              "której mowa w ustawie z dnia 8 marca 2013 r.\n5. Zleceniodawca nie może potrącać swoich wierzytelności z "
              "wynagrodzenia Przewoźnika bez jego pisemnej zgody, z wyjątkiem kar umownych uznanych przez Przewoźnika.",
              "1. The Carrier issues invoices in the Polish National e-Invoicing System (KSeF) " +
              ({"half_month": "twice a month (1st–15th and 16th–end of month)", "month": "once a month",
                "order": "separately for each order"}[c["invoicing"]]) + " and e-mails their visualisation to the address "
              f"given by the Client.\n2. Payment is due within {term_en}.\n3. EUR invoices show the PLN conversion at the "
              "NBP average rate of the last business day before the invoice date.\n4. Late payment bears statutory interest "
              "for commercial transactions and the compensation under the Polish Act of 8 March 2013.\n5. The Client may "
              "not set off its claims against the Carrier's remuneration without written consent, except contractual "
              "penalties accepted by the Carrier.",
              "1. Der Frachtführer stellt Rechnungen im polnischen KSeF-System aus (" +
              ({"half_month": "zweimal monatlich", "month": "monatliche Sammelrechnung", "order": "je Auftrag"}[c["invoicing"]])
              + ") und übersendet deren Visualisierung per E-Mail.\n"
              f"2. Zahlungsziel: {term_de}.\n3. EUR-Rechnungen enthalten die Umrechnung in PLN zum NBP-Mittelkurs des "
              "letzten Arbeitstages vor dem Rechnungsdatum.\n4. Bei Verzug gelten die gesetzlichen Verzugszinsen im "
              "Geschäftsverkehr.\n5. Eine Aufrechnung ist nur mit schriftlicher Zustimmung zulässig, ausgenommen vom "
              "Frachtführer anerkannte Vertragsstrafen."))
    L.append(("§ 8. Odpowiedzialność", "§ 8. Liability", "§ 8. Haftung",
              "1. Przewoźnik odpowiada za utratę, ubytek lub uszkodzenie przesyłki od przyjęcia do wydania oraz za "
              "opóźnienie w dostawie na zasadach Konwencji CMR (w przewozach krajowych – Prawa przewozowego).\n2. "
              "Odszkodowanie za utratę lub ubytek nie przekracza 8,33 SDR za kilogram brakującej wagi brutto (art. 23 "
              "Konwencji CMR), a za opóźnienie – wysokości przewoźnego.\n3. Uszkodzenia i braki odbiorca odnotowuje w polu "
              "24 listu przewozowego CMR w chwili wydania towaru.",
              "1. The Carrier is liable for loss of or damage to the goods between taking over and delivery and for delay, "
              "under the CMR Convention (domestic: Transport Law).\n2. Compensation for loss shall not exceed 8.33 SDR per "
              "kilogram of gross weight short (art. 23 CMR) and for delay the carriage charges.\n3. Damage and shortages "
              "are noted by the consignee in box 24 of the CMR at delivery.",
              "1. Der Frachtführer haftet für Verlust, Beschädigung und Lieferfristüberschreitung nach dem CMR.\n2. Die "
              "Entschädigung ist auf 8,33 SZR je Kilogramm des fehlenden Bruttogewichts (Art. 23 CMR), bei Verspätung auf "
              "die Fracht begrenzt.\n3. Schäden und Fehlmengen vermerkt der Empfänger bei Ablieferung in Feld 24 des CMR."))
    L.append(("§ 9. Reklamacje i kary umowne", "§ 9. Claims and penalties", "§ 9. Reklamationen und Vertragsstrafen",
              "1. Reklamacje składa się pisemnie lub e-mailem na adres reklamacje@wislotrans-poznan.pl w terminie 7 dni od "
              "dnia dostawy, z kopią CMR i protokołem szkody. Przewoźnik odpowiada w terminie 30 dni.\n2. Za niepodstawienie "
              "pojazdu w potwierdzonym terminie Zleceniodawca może obciążyć Przewoźnika karą 50% frachtu danej relacji, a "
              "za opóźnienie dostawy powyżej 4 godzin – karą 250 EUR (1 000 zł w przewozach krajowych), notą obciążeniową.",
              "1. Claims are made in writing or by e-mail to reklamacje@wislotrans-poznan.pl within 7 days of delivery, "
              "with a copy of the CMR and a damage report. The Carrier answers within 30 days.\n2. If the vehicle is not "
              "provided at the confirmed time the Client may charge 50% of the lane freight; for a delivery delay over 4 "
              "hours, EUR 250, by debit note.",
              "1. Reklamationen sind innerhalb von 7 Tagen nach Ablieferung schriftlich oder per E-Mail an "
              "reklamacje@wislotrans-poznan.pl mit CMR-Kopie und Schadensprotokoll einzureichen. Antwort binnen 30 Tagen.\n"
              "2. Bei Nichtgestellung kann der Auftraggeber 50 % der Fracht, bei Lieferverzug über 4 Stunden 250 EUR per "
              "Belastungsanzeige berechnen."))
    L.append(("§ 10. Poufność i dane osobowe", "§ 10. Confidentiality and personal data", "§ 10. Vertraulichkeit und Datenschutz",
              "Strony zachowują w poufności warunki handlowe i informacje uzyskane w związku z umową. Dane osobowe kierowców "
              "i pracowników przetwarzane są wyłącznie w celu wykonania umowy zgodnie z RODO.",
              "The parties keep commercial terms and information obtained under this agreement confidential. Personal data "
              "of drivers and staff are processed only to perform the agreement, in line with the GDPR.",
              "Die Parteien behandeln Konditionen und Informationen vertraulich. Personenbezogene Daten werden nur zur "
              "Vertragserfüllung gemäß DSGVO verarbeitet."))
    L.append(("§ 11. Okres obowiązywania", "§ 11. Term", "§ 11. Laufzeit",
              "Umowa zostaje zawarta na czas nieokreślony. Każda ze stron może ją wypowiedzieć z zachowaniem trzymiesięcznego "
              "okresu wypowiedzenia ze skutkiem na koniec miesiąca kalendarzowego.",
              "The agreement is concluded for an indefinite period. Either party may terminate it with three months' notice "
              "to the end of a calendar month.",
              "Der Vertrag wird auf unbestimmte Zeit geschlossen und kann mit einer Frist von drei Monaten zum Monatsende "
              "gekündigt werden."))
    L.append(("§ 12. Postanowienia końcowe", "§ 12. Final provisions", "§ 12. Schlussbestimmungen",
              "1. Zmiany umowy, w tym Cennika, wymagają formy pisemnej (aneksu) pod rygorem nieważności.\n2. Spory "
              "rozstrzyga sąd właściwy dla siedziby Przewoźnika (Poznań).\n3. Umowę sporządzono w dwóch jednobrzmiących "
              "egzemplarzach" + (", w wersji dwujęzycznej; w razie rozbieżności rozstrzyga wersja polska." if c["country"] != "PL" else "."),
              "1. Amendments, including to the Rate Card, must be made in writing (addendum).\n2. Disputes are settled by "
              "the court competent for the Carrier's seat (Poznań).\n3. Executed in two counterparts in a bilingual "
              "version; in case of discrepancy the Polish version prevails.",
              "1. Änderungen, einschließlich der Preisliste, bedürfen der Schriftform (Nachtrag).\n2. Gerichtsstand ist "
              "Poznań.\n3. Zweisprachig in zwei Ausfertigungen; bei Abweichungen gilt die polnische Fassung."))
    return L


def _sig_block(cl, when, signed, rng, lang):
    who, role = client_signatory(cl)
    c = B.CUS[cl]
    left = [P("Przewoźnik / Carrier" if lang != "pl" else "Przewoźnik", "b", SC)]
    right = [P("Zleceniodawca / Client" if lang == "en" else ("Zleceniodawca / Auftraggeber" if lang == "de" else "Zleceniodawca"), "b", SC)]
    if signed:
        left += [TStamp(["WISŁOTRANS LOGISTYKA Sp. z o.o.", "ul. Starołęcka 214, 61-361 Poznań", f"NIP {B.NIP_F}"],
                        seed=f"st|{cl}|{when}"), D.Signature(f"kn|{cl}|{when}")]
        right += [TStamp([c["legal_name"].upper()[:32], f"{c['street']}, {c['postal']} {c['city']}"], seed=f"sc|{cl}|{when}",
                         color="#7A1F3D"), D.Signature(f"cs|{cl}|{when}")]
    else:
        left += [Spacer(1, 22 * mm)]
        right += [Spacer(1, 22 * mm)]
    left += [P("Krzysztof Nowak – Prezes Zarządu", "n", SC)]
    right += [P(f"{who} – {role}", "n", SC)]
    t = Table([[left, right]], colWidths=[85 * mm, 85 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def rate_table(cl, year, S=SS):
    lanes = [l for l in B.LANES.values() if l["client"] == cl]
    rows = [["Nr", "Miejsce załadunku", "Miejsce rozładunku", "Km", "Waluta", "Fracht netto"]]
    for i, l in enumerate(lanes, 1):
        so, sd = B.SITES[l["origin"]], B.SITES[l["dest"]]
        rows.append([i, f"{so['name']}\n{so['postal']} {so['city']} ({so['country']})",
                     f"{sd['name']}\n{sd['postal']} {sd['city']} ({sd['country']})", l["km"], l["currency"],
                     pl(dec(l[f"price_{year}"]))])
    return table(rows, [9 * mm, 62 * mm, 62 * mm, 12 * mm, 13 * mm, 22 * mm], right=(3, 5), font_size=7.4, S=S, zebra=True)


def contract_pdf(cl, signed=True):
    c = B.CUS[cl]
    u = contract_of(cl)
    signed_on = dd(u["signed"])
    lang = c["lang"] if c["country"] != "PL" else "pl"
    two = c["country"] != "PL"
    sec = 2 if lang == "de" else 1
    story = []
    ttl = {"pl": "UMOWA RAMOWA O ŚWIADCZENIE USŁUG PRZEWOZOWYCH", "en": "FRAMEWORK AGREEMENT FOR ROAD TRANSPORT SERVICES",
           "de": "RAHMENVERTRAG ÜBER STRASSENGÜTERTRANSPORTE"}
    story.append(P(f"{ttl['pl']} nr {u['id']}", "h2", SC))
    if two:
        story.append(P(f"{ttl[lang]} No. {u['id']}", "h3", SC))
    story.append(P(f"zawarta w dniu {fecha_larga(signed_on)} w Poznaniu pomiędzy:", "n", SC))
    story.append(Spacer(1, 2 * mm))
    story.append(P(f"{B.NAME} z siedzibą w Poznaniu ({B.ADDR1}, {B.ADDR2}), wpisaną do rejestru przedsiębiorców KRS pod "
                   f"numerem {B.EMP['krs']} ({B.EMP['court']}), NIP {B.NIP_F}, REGON {B.EMP['regon']}, kapitał zakładowy "
                   f"2 500 000,00 zł, reprezentowaną przez Krzysztofa Nowaka – Prezesa Zarządu, zwaną dalej "
                   f"„Przewoźnikiem”,", "j", SC))
    who, role = client_signatory(cl)
    idtxt = f"NIP {c['nip'][:3]}-{c['nip'][3:6]}-{c['nip'][6:8]}-{c['nip'][8:]}" if c["country"] == "PL" else f"VAT {c['vat_id']}"
    story.append(P(f"a {c['legal_name']} z siedzibą w {c['city']} ({c['street']}, {c['postal']} {c['city']}, "
                   f"{B.CC_NAME.get(c['country'])}), {idtxt}, reprezentowaną przez {who} – {role}, zwaną dalej "
                   "„Zleceniodawcą”.", "j", SC))
    story.append(Spacer(1, 3 * mm))
    for t in clauses(cl):
        if two:
            right_title = t[1] if lang == "en" else t[2]
            right_body = t[3 + sec]
            tbl = Table([[[P(t[0], "h3", SC), P(t[3], "j", SC)], [P(right_title, "h3", SC), P(right_body, "j", SC)]]],
                        colWidths=[86 * mm, 86 * mm])
            tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEAFTER", (0, 0), (0, -1), 0.3, colors.grey)]))
            story.append(tbl)
        else:
            story.append(P(t[0], "h3", SC))
            story.append(P(t[3], "j", SC))
    story.append(P("Załączniki: nr 1 – Cennik (zmieniany aneksami); nr 2 – kopia polisy OCP przewoźnika; nr 3 – kopia "
                   "licencji wspólnotowej; nr 4 – osoby kontaktowe.", "n", SC))
    story.append(Spacer(1, 8 * mm))
    story.append(KeepTogether([_sig_block(cl, signed_on, signed, B.R("sig", cl), lang)]))
    story.append(PageBreak())
    story.append(P("Załącznik nr 4 – Osoby kontaktowe", "h3", SC))
    rows = [["Strona", "Osoba", "Funkcja", "E-mail / telefon"],
            ["Przewoźnik", "Tomasz Wójcik", "Kierownik Spedycji", f"{B.MAILBOX['spedycja']} / +48 61 874 22 15"],
            ["Przewoźnik", "Ewa Szymańska", "Kierownik ds. Rozliczeń", f"{B.MAILBOX['rozliczenia']} / +48 61 874 22 31"],
            ["Przewoźnik", "Joanna Kozłowska", "Specjalista ds. Reklamacji", "reklamacje@wislotrans-poznan.pl"],
            ["Zleceniodawca", c["contact"], c["contact_role"], c["contact_email"]]]
    story.append(table(rows, [28 * mm, 38 * mm, 45 * mm, 63 * mm], font_size=8, S=SC))
    return story


def addendum_story(cl, an, signed=True):
    c = B.CUS[cl]
    u = contract_of(cl)
    cen = next(x for x in B.CEN if x["client"] == cl and x["valid_from"] == an["valid_from"])
    year = int(cen["year"])
    story = [P(f"ANEKS NR {an['id'].split('/A')[-1]}", "h2", SC),
             P(f"do Umowy ramowej o świadczenie usług przewozowych nr {u['id']} z dnia {d_pl(dd(u['signed']))}", "b", SC),
             P(f"zawarty w dniu {fecha_larga(dd(an['signed']))} pomiędzy {B.NAME} (Przewoźnik) a {c['legal_name']} "
               f"(Zleceniodawca).", "n", SC), Spacer(1, 3 * mm),
             P("§ 1", "h3", SC),
             P(f"Strony ustalają nowy Cennik – Załącznik nr 1 do Umowy – obowiązujący dla zleceń z datą załadunku od "
               f"{d_pl(dd(cen['valid_from']))} do {d_pl(dd(cen['valid_to']))}. Dotychczasowy cennik traci moc z dniem "
               f"{d_pl(dd(cen['valid_from']) - dt.timedelta(days=1))}.", "j", SC),
             P("§ 2", "h3", SC)]
    if cen["fuel"] == "true":
        story.append(P(f"Parametry dopłaty paliwowej (§ 6 ust. 2 Umowy): cena bazowa I₀ = {pl(dec(cen['fuel_base']))} zł/l netto, "
                       f"udział paliwa U = {pl(dec(cen['fuel_share']) * 100, 0)}%. Indeks: średnia miesięczna hurtowa cena "
                       "oleju napędowego netto z miesiąca poprzedzającego miesiąc załadunku.", "j", SC))
    else:
        story.append(P("Ceny obejmują koszt paliwa; dopłata paliwowa nie jest naliczana.", "j", SC))
    eur = c["country"] != "PL" or cl == "K10"
    story.append(P(f"Czas wolny na załadunek i rozładunek: {cen['free_hours']} godziny. Postój: "
                   f"{pl(dec(cen['wait_eur' if eur else 'wait_pln']))} {'EUR' if eur else 'zł'} netto za każdą pełną "
                   f"godzinę. Dodatkowy punkt: {pl(dec(cen['stop_eur' if eur else 'stop_pln']))} {'EUR' if eur else 'zł'} netto.", "j", SC))
    story.append(P("§ 3", "h3", SC))
    story.append(P("Pozostałe postanowienia Umowy pozostają bez zmian. Aneks sporządzono w dwóch jednobrzmiących "
                   "egzemplarzach, po jednym dla każdej ze stron.", "j", SC))
    story.append(Spacer(1, 6 * mm))
    story.append(KeepTogether([_sig_block(cl, dd(an["signed"]), signed, B.R("sig", an["id"]), "pl")]))
    story.append(PageBreak())
    story.append(P(f"Załącznik nr 1 – Cennik {year} ({cen['id']})", "h3", SC))
    story.append(rate_table(cl, year))
    return story


def contract_files(cl, sample=False):
    c = B.CUS[cl]
    u = contract_of(cl)
    short = c["optima_akronim"].title().replace(" ", "")
    folder = B.out(FOLDER, "Umowy", "Klienci", c["legal_name"].replace("/", "-"))
    r = B.R("cfiles", cl)
    out = []
    signed_on = dd(u["signed"])
    names = [f"Umowa ramowa {u['id'].replace('/', '-')} {short} - podpisana.pdf",
             f"{short}_umowa_przewozowa_{signed_on.year}_skan.pdf", f"UMOWA {c['optima_akronim']} {signed_on:%d.%m.%Y} podpisana.pdf"]
    path = os.path.join(folder, names[r.randrange(3)])
    D.scan_story(path, contract_pdf(cl, True), seed=f"scan|{cl}", when=signed_on + dt.timedelta(days=3),
                 title="", margins=(20, 20, 20, 20))
    out.append((path, "umowa_ramowa", u["id"]))
    if not sample and r.random() < 0.5:
        p2 = os.path.join(folder, f"Umowa ramowa {short} - projekt v{r.randint(2, 4)}.docx")
        D.docx(p2, [("h1", f"UMOWA RAMOWA O ŚWIADCZENIE USŁUG PRZEWOZOWYCH nr {u['id']}"),
                    ("meta", "PROJEKT – do uzgodnienia z działem prawnym klienta")] +
               [x for t in clauses(cl) for x in (("h2", t[0]), ("p", t[3]))], title="Umowa ramowa – projekt",
               author="Michał Dąbrowski", when=signed_on - dt.timedelta(days=r.randint(10, 30)))
        out.append((p2, "umowa_ramowa_projekt", u["id"]))
    for an in addenda(cl):
        if sample and an["valid_from"][:4] != "2026":
            continue
        d0 = dd(an["signed"])
        nm = r.choice([f"Aneks {an['id'].split('/A')[-1]} - cennik {an['valid_from'][:4]} - {short}.pdf",
                       f"aneks_{an['id'].split('/A')[-1]}_{short}_{d0:%Y%m%d}.pdf",
                       f"{c['optima_akronim']} aneks nr {an['id'].split('/A')[-1]} podpisany.pdf"])
        p3 = os.path.join(folder, nm)
        D.scan_story(p3, addendum_story(cl, an), seed=f"scan|{an['id']}", when=d0 + dt.timedelta(days=2),
                     margins=(20, 20, 20, 20))
        out.append((p3, "aneks_cennik", an["id"]))
    return out


# ------------------------------------------------------------------ rate cards (XLSX)
def rate_card(cl, year, sample=False):
    c = B.CUS[cl]
    cen = cennik(cl, year)
    lanes = [l for l in B.LANES.values() if l["client"] == cl]
    eur = c["country"] != "PL" or cl == "K10"
    rows = [[f"CENNIK {year} – {c['legal_name']}"], [f"Załącznik nr 1 do umowy {contract_of(cl)['id']} – obowiązuje od "
                                                     f"{d_pl(dd(cen['valid_from']))} do {d_pl(dd(cen['valid_to']))}"], [],
            ["Lp.", "Załadunek", "Kod / miasto zał.", "Kraj", "Rozładunek", "Kod / miasto rozł.", "Kraj", "Km",
             "Fracht netto", "Waluta", "Uwagi"]]
    for i, l in enumerate(lanes, 1):
        so, sd = B.SITES[l["origin"]], B.SITES[l["dest"]]
        rows.append([i, so["name"], f"{so['postal']} {so['city']}", so["country"], sd["name"], f"{sd['postal']} {sd['city']}",
                     sd["country"], int(l["km"]), dec(l[f"price_{year}"]), l["currency"],
                     "chłodnia +2/+6 °C" if cl == "K03" else ""])
    cond = [["Warunek", "Wartość"], ["Czas wolny na załadunek / rozładunek", f"{cen['free_hours']} h"],
            ["Postój ponad czas wolny (za pełną godzinę)", f"{pl(dec(cen['wait_eur' if eur else 'wait_pln']))} {'EUR' if eur else 'PLN'}"],
            ["Dodatkowy punkt załadunku/rozładunku", f"{pl(dec(cen['stop_eur' if eur else 'stop_pln']))} {'EUR' if eur else 'PLN'}"],
            ["Dopłata paliwowa", "tak" if cen["fuel"] == "true" else "nie (ceny all-in)"],
            ["Cena bazowa ON (I₀), zł/l netto", float(dec(cen["fuel_base"])) if cen["fuel"] == "true" else "–"],
            ["Udział paliwa we frachcie (U)", float(dec(cen["fuel_share"])) if cen["fuel"] == "true" else "–"],
            ["Wzór", "D = (I − I₀) / I₀ × U; I = średnia hurtowa cena ON z miesiąca poprzedzającego załadunek; zaokr. 0,1 pp"],
            ["Termin płatności", f"{c['pay_days']} dni" + (" od otrzymania CMR" if c["term_basis"] == "documents" else "")]]
    sheets = [{"name": f"Relacje {year}", "rows": rows, "bold_rows": [0, 3], "freeze": "A5", "autofilter": False},
              {"name": "Warunki", "rows": cond}]
    if cen["fuel"] == "true":
        idx = [["Miesiąc indeksu", "Indeks ON [zł/l]", "Miesiąc załadunku", "Dopłata [%]"]]
        for m, v in sorted(B.FUEL_IDX.items()):
            y, mo = int(m[:4]), int(m[5:])
            nxt = f"{y + (mo == 12)}-{mo % 12 + 1:02d}"
            p = max(Decimal(0), ((v - dec(cen["fuel_base"])) / dec(cen["fuel_base"]) * dec(cen["fuel_share"]) * 100)
                    .quantize(Decimal("0.1"), rounding="ROUND_HALF_UP"))
            if nxt[:4] == str(year) or m[:4] == str(year):
                idx.append([m, v, nxt, p])
        sheets.append({"name": "Dopłata paliwowa", "rows": idx})
    r = B.R("cname", cl, year)
    short = c["optima_akronim"].title().replace(" ", "")
    name = r.choice([f"Cennik {c['optima_akronim']} {year}.xlsx", f"Cennik_{short}_{year}_v{r.randint(1, 3)}.xlsx",
                     f"CENNIK {year} {c['legal_name'].split(' Sp.')[0].split(' S.A.')[0]}.xlsx", f"{short} - stawki {year} FINAL.xlsx"])
    path = B.out(FOLDER, "Cenniki", str(year), name)
    D.xlsx(path, sheets, creator="Michał Dąbrowski", when=dt.datetime.combine(dd(cen["valid_from"]) - dt.timedelta(days=20),
                                                                               dt.time(14, 20)), date_fmt="DD.MM.YYYY",
           num_fmt="#,##0.00")
    return path


# ------------------------------------------------------------------ claims
CLAIM_LANG = {"pl": "pl", "de": "de", "en": "en"}


def claim_letter(cl_row):
    o = B.ORD_BY[cl_row["order"]]
    c = B.CUS[o["client"]]
    lang = c["lang"]
    opened = dd(cl_row["opened"])
    amt = cl_row["amount"]
    cur = cl_row["currency"]
    sd = B.SITES[o["dest"]]
    who = c["contact"]
    if lang == "de":
        body = [P(f"{c['legal_name']}", "b", SS), P(f"{c['street']}, {c['postal']} {c['city']}", "n", SS), Spacer(1, 6 * mm),
                P(f"{B.NAME}\nAbt. Reklamationen\n{B.ADDR1}\n{B.ADDR2}, Polen", "n", SS), Spacer(1, 6 * mm),
                P(f"Herford, {opened.strftime('%d.%m.%Y')}", "r", SS),
                P(f"Reklamation – Auftrag {o['client_ref']} / Ihr Auftrag {o['id']}, CMR {o['cmr_no']}", "b", SS),
                P("Sehr geehrte Damen und Herren,", "n", SS),
                P(f"bei der Anlieferung am {d_pl(dd(o['delivered']))} in {sd['city']} ({sd['name']}) wurde Folgendes festgestellt: "
                  f"{cl_row['kind']}. {('Vermerk im CMR (Feld 24): ' + o['remarks_cmr']) if o['remarks_cmr'] else ''}", "j", SS),
                P(f"Wir machen hiermit Schadenersatz in Höhe von {pl(dec(amt))} {cur} geltend" if amt else
                  "Die Schadenshöhe wird nach Prüfung durch unsere Qualitätssicherung mitgeteilt.", "j", SS),
                P("Anlagen: CMR-Kopie, Fotos, Schadensprotokoll.", "n", SS), Spacer(1, 6 * mm),
                P(f"Mit freundlichen Grüßen\n{who}\n{c['contact_role']}", "n", SS)]
    elif lang == "en":
        body = [P(c["legal_name"], "b", SS), P(f"{c['street']}, {c['postal']} {c['city']}", "n", SS), Spacer(1, 6 * mm),
                P(f"To: {B.NAME} – Claims Department\n{B.ADDR1}, {B.ADDR2}, Poland", "n", SS), Spacer(1, 6 * mm),
                P(f"{c['city']}, {opened.strftime('%d/%m/%Y')}", "r", SS),
                P(f"CLAIM – our ref. {o['client_ref']}, your order {o['id']}, CMR {o['cmr_no']}", "b", SS),
                P("Dear Sir or Madam,", "n", SS),
                P(f"On delivery on {d_pl(dd(o['delivered']))} at {sd['name']}, {sd['city']}, the following was found: "
                  f"{cl_row['kind']}. {('Remark on the CMR (box 24): ' + o['remarks_cmr']) if o['remarks_cmr'] else ''}", "j", SS),
                P(f"We hereby claim {pl(dec(amt))} {cur}." if amt else "The amount will follow after inspection.", "j", SS),
                P("Attachments: CMR copy, photos, damage report.", "n", SS), Spacer(1, 6 * mm),
                P(f"Kind regards,\n{who}\n{c['contact_role']}", "n", SS)]
    else:
        body = [P(c["legal_name"], "b", SS), P(f"{c['street']}, {c['postal']} {c['city']}", "n", SS), Spacer(1, 6 * mm),
                P(f"{B.NAME}\nDział Reklamacji\n{B.ADDR1}\n{B.ADDR2}", "n", SS), Spacer(1, 6 * mm),
                P(f"{c['city']}, dnia {d_pl(opened)}", "r", SS),
                P(f"REKLAMACJA – zlecenie {o['client_ref']} (Wasz nr {o['id']})", "b", SS),
                P("Szanowni Państwo,", "n", SS),
                P(f"przy rozładunku w dniu {d_pl(dd(o['delivered']))} w {sd['city']} ({sd['name']}) stwierdzono: "
                  f"{cl_row['kind']}. {('Adnotacja odbiorcy: ' + o['remarks_cmr']) if o['remarks_cmr'] else ''}", "j", SS),
                P(f"W związku z powyższym wnosimy o pokrycie szkody w kwocie {pl(dec(amt))} {cur}." if amt else
                  "Wartość szkody zostanie przekazana po inwentaryzacji.", "j", SS),
                P("Załączniki: kopia dokumentu przewozowego, zdjęcia, protokół szkody.", "n", SS), Spacer(1, 6 * mm),
                P(f"Z poważaniem\n{who}\n{c['contact_role']}", "n", SS)]
    return body


def damage_report(cl_row):
    o = B.ORD_BY[cl_row["order"]]
    k = B.KUR_BY[o["kurs"]]
    sd = B.SITES[o["dest"]]
    plate = B.VEH[k["vehicle"]]["plate"] if k["own"] == "true" else k["sub_plate"]
    drv = B.DRV[k["driver"]]["name"] if k["own"] == "true" else k["sub_driver"]
    rows = [["Data i godzina", d_pl(dd(o["delivered"])) + " " + o["unload_depart"][11:]],
            ["Miejsce", f"{sd['name']}, {sd['street']}, {sd['postal']} {sd['city']}"],
            ["Przewoźnik / nr rej.", f"Wisłotrans Logistyka / {plate}"], ["Kierowca", drv],
            ["Nr CMR / zlecenia", f"{o['cmr_no'] or '—'} / {o['id']}"],
            ["Towar", f"{o['goods']}, {o['pallets']} pal., {o['weight_kg']} kg"],
            ["Opis szkody", cl_row["kind"] + (f" – {o['remarks_cmr']}" if o["remarks_cmr"] else "")],
            ["Stan zabezpieczenia ładunku", "pasy: tak · narożniki: tak · plomba: " + ("nienaruszona" if B.R("pl", o["id"]).random() < 0.8 else "brak")]]
    return [P("PROTOKÓŁ SZKODY / SCHADENSPROTOKOLL / DAMAGE REPORT", "h2", SS), Spacer(1, 3 * mm),
            table(rows, [55 * mm, 115 * mm], header=False, font_size=9, S=SS), Spacer(1, 10 * mm),
            Table([[[P("Odbiorca / Empfänger", "b", SS), D.Signature("dr1" + o["id"])],
                    [P("Kierowca / Fahrer", "b", SS), D.Signature("dr2" + o["id"])]]], colWidths=[85 * mm, 85 * mm])]


def response_docx(cl_row, path):
    o = B.ORD_BY[cl_row["order"]]
    c = B.CUS[o["client"]]
    st = cl_row["status"]
    d0 = dd(cl_row["closed"]) or dd(cl_row["opened"]) + dt.timedelta(days=14)
    if st.startswith("uznana") or st == "nota obciążeniowa":
        dec_txt = ("Reklamacja zostaje uznana. " + (f"Kwota zostanie rozliczona fakturą korygującą {cl_row['credit_note']}."
                                                     if cl_row["credit_note"] else
                                                     "Szkoda została zgłoszona do ubezpieczyciela OCP przewoźnika, który "
                                                     "skontaktuje się z Państwem w sprawie wypłaty odszkodowania."
                                                     if "OCP" in st else
                                                     "Akceptujemy potrącenie kwoty wskazanej w nocie obciążeniowej."))
    elif st == "odrzucona":
        dec_txt = ("Reklamacja nie zostaje uznana: w liście przewozowym CMR (pole 24) odbiorca nie wniósł zastrzeżeń, a "
                   "towar został przyjęty bez uwag. Zgodnie z art. 30 Konwencji CMR przyjęcie przesyłki bez zastrzeżeń "
                   "stanowi domniemanie jej dostarczenia w stanie opisanym w liście przewozowym.")
    else:
        dec_txt = "Reklamacja jest w trakcie rozpatrywania; oczekujemy na dokumentację zdjęciową od kierowcy oraz zapis GPS."
    D.docx(path, [("p", f"Poznań, {d_pl(d0)}"), ("p", f"{c['legal_name']}\n{c['street']}\n{c['postal']} {c['city']}"),
                  ("h2", f"Odpowiedź na reklamację {cl_row['id']}"),
                  ("p", f"Dotyczy: zlecenie {o['id']} (Państwa nr {o['client_ref']}), CMR {o['cmr_no'] or '—'}, "
                        f"rozładunek {d_pl(dd(o['delivered']))}."),
                  ("p", "Szanowni Państwo,"), ("p", dec_txt),
                  ("p", "W razie pytań pozostaję do dyspozycji."),
                  ("p", "Z poważaniem\nJoanna Kozłowska\nSpecjalista ds. Reklamacji\nreklamacje@wislotrans-poznan.pl")],
           title=f"Odpowiedź na reklamację {cl_row['id']}", author="Joanna Kozłowska", when=d0)


def claims(sample=False):
    out = []
    lst = B.CLAIMS if not sample else [c for c in B.CLAIMS if c["id"] in (B.TRAPS["T10"]["refs"].split("|")[1],)] + B.CLAIMS[3:4]
    for cr in lst:
        o = B.ORD_BY[cr["order"]]
        c = B.CUS[o["client"]]
        folder = B.out(FOLDER, "Reklamacje", "2026", f"{cr['id'].replace('/', '-')} {c['optima_akronim']}")
        r = B.R("claimf", cr["id"])
        opened = dd(cr["opened"])
        p1 = os.path.join(folder, D.fname(r.choice({"pl": [f"reklamacja {o['client_ref']}.pdf", f"Pismo klienta {d_pl(opened)}.pdf",
                                                   "REKLAMACJA.pdf"],
                                            "en": ["claim letter.pdf", f"Claim {o['client_ref']}.pdf"],
                                            "de": ["Reklamation.pdf", f"Reklamation {o['client_ref']}.pdf"]}[c["lang"]])))
        D.build_pdf(p1, claim_letter(cr), title="", author=c["legal_name"], margins=(22, 22, 22, 22))
        out.append((p1, "pismo_klienta", cr["id"]))
        if "uszkodzenie" in cr["kind"] or "brak" in cr["kind"]:
            p2 = os.path.join(folder, f"protokol szkody {o['id'].replace('/', '-')}.pdf")
            D.scan_story(p2, damage_report(cr), seed=f"dmg|{cr['id']}", when=opened)
            out.append((p2, "protokol_szkody", cr["id"]))
        if cr["status"] != "w toku" or r.random() < 0.3:
            p3 = os.path.join(folder, f"Odpowiedź na reklamację {cr['id'].replace('/', '-')}.docx")
            response_docx(cr, p3)
            out.append((p3, "odpowiedz", cr["id"]))
    # register kept by Joanna
    rows = [["Nr reklamacji", "Data zgłoszenia", "Klient", "Nr zlecenia", "Rodzaj", "Kwota roszczenia", "Waluta", "Status",
             "Sposób rozliczenia", "Data zamknięcia", "Faktura korygująca"]]
    for cr in B.CLAIMS:
        o = B.ORD_BY[cr["order"]]
        rows.append([cr["id"], dd(cr["opened"]), B.CUS[o["client"]]["optima_akronim"], o["id"], cr["kind"],
                     dec(cr["amount"]) if cr["amount"] else None, cr["currency"], cr["status"], cr["settlement"],
                     dd(cr["closed"]) if cr["closed"] else None, cr["credit_note"]])
    p = B.out(FOLDER, "Reklamacje", "Rejestr reklamacji 2026.xlsx")
    D.xlsx(p, [{"name": "Rejestr 2026", "rows": rows, "autofilter": True}], creator="Joanna Kozłowska",
           when=dt.datetime(2026, 12, 4, 15, 40), date_fmt="DD.MM.YYYY")
    out.append((p, "rejestr", ""))
    return out


# ------------------------------------------------------------------ subcontractors and storage
def sub_agreement(code):
    s = B.SUP[code]
    r = B.R("subag", code)
    d0 = dt.date(r.choice([2021, 2022, 2023, 2024]), r.randint(1, 12), r.randint(2, 27))
    story = [P(f"UMOWA O WSPÓŁPRACY PRZEWOZOWEJ (PODWYKONAWSTWO) nr UP/{d0.year}/{code[1:]}", "h2", SC),
             P(f"zawarta w dniu {fecha_larga(d0)} w Poznaniu pomiędzy {B.NAME} (Zleceniodawca) a {s['name']}, "
               f"{s['street']}, {s['postal']} {s['city']}, NIP {s['nip']} (Przewoźnik).", "j", SC)]
    for t_, txt in [("§ 1. Przedmiot", "Przewoźnik wykonuje na podstawie jednostkowych zleceń przewozowych (PZ) "
                     "przewozy drogowe powierzane przez Zleceniodawcę, w imieniu własnym i na własną odpowiedzialność."),
                    ("§ 2. Wymogi", "Przewoźnik posiada licencję, ubezpieczenie OCP min. 200 000 EUR, pojazdy z GPS i "
                     "przestrzega przepisów o czasie pracy kierowców oraz pakietu mobilności."),
                    ("§ 3. Zakaz bezpośredniego kontaktu", "Przewoźnik nie nawiązuje współpracy z klientami "
                     "Zleceniodawcy poznanymi przy wykonywaniu zleceń przez 12 miesięcy; kara umowna 20 000 zł."),
                    ("§ 4. Wynagrodzenie i płatność", "Fracht wskazany w zleceniu PZ. Faktura w KSeF " +
                     ("za każde zlecenie" if s["invoicing"] == "order" else "zbiorczo za miesiąc") + ", wraz z "
                     "oryginałem CMR przesłanym pocztą. Termin płatności 45 dni od otrzymania faktury i dokumentów."),
                    ("§ 5. Odpowiedzialność", "Przewoźnik odpowiada za szkody w przesyłce na zasadach Konwencji CMR i "
                     "Prawa przewozowego oraz za kary nałożone na Zleceniodawcę przez klienta z jego winy.")]:
        story += [P(t_, "h3", SC), P(txt, "j", SC)]
    story += [Spacer(1, 8 * mm), Table([[[P("Zleceniodawca", "b", SC), D.Signature("s1" + code), P("Tomasz Wójcik – pełnomocnik", "n", SC)],
                                         [P("Przewoźnik", "b", SC), D.Signature("s2" + code), P(s["name"], "n", SC)]]],
                                       colWidths=[85 * mm, 85 * mm])]
    path = B.out(FOLDER, "Umowy", "Podwykonawcy", f"Umowa podwykonawcza {s['name'].replace('/', '-')} {d0.year}.pdf")
    D.scan_story(path, story, seed=f"sub|{code}", when=d0 + dt.timedelta(days=2))
    return path


def storage_contract():
    u = next(x for x in B.UMOWY if x["kind"] == "umowa_skladowania")
    c = B.CUS["K06"]
    d0 = dd(u["signed"])
    story = [P(f"UMOWA SKŁADOWANIA I OBSŁUGI MAGAZYNOWEJ nr {u['id']}", "h2", SC),
             P(f"zawarta w dniu {fecha_larga(d0)} pomiędzy {B.NAME} (Przechowawca) a {c['legal_name']} (Składający).", "j", SC)]
    for t_, txt in [("§ 1. Przedmiot", "Przechowawca przyjmuje na skład towary Składającego (sprzęt AGD na paletach EUR) "
                     "w magazynie przy ul. Rolnej 9 w Tarnowie Podgórnym i świadczy usługi przyjęcia, składowania i wydania."),
                    ("§ 2. Stawki", "Składowanie: 28,00 zł netto za paletę za miesiąc, liczone od średniego stanu "
                     "miesięcznego; przyjęcie: 8,50 zł netto za paletę; wydanie: 8,50 zł netto za paletę."),
                    ("§ 3. Rozliczenie", "Faktura zbiorcza w KSeF za miesiąc kalendarzowy, termin płatności 45 dni."),
                    ("§ 4. Inwentaryzacja", "Inwentaryzacja na koniec każdego kwartału, różnice wyjaśniane protokołem."),
                    ("§ 5. Ubezpieczenie", "Towar ubezpieczony przez Składającego; Przechowawca posiada OC działalności.")]:
        story += [P(t_, "h3", SC), P(txt, "j", SC)]
    story += [Spacer(1, 6 * mm), _sig_block("K06", d0, True, B.R("st"), "pl")]
    path = B.out(FOLDER, "Umowy", "Klienci", c["legal_name"], "Umowa skladowania Electra-Dom 2024 podpisana.pdf")
    D.scan_story(path, story, seed="storage", when=d0 + dt.timedelta(days=3))
    return path


def run():
    n = 0
    docs_rows = []
    clients = sorted({c["client"] for c in B.CEN}) if not B.SAMPLE else ["K02", "K07"]
    for cl in clients:
        for p, kind, ref in contract_files(cl, sample=B.SAMPLE):
            docs_rows.append([os.path.relpath(p, B.OUT), kind, cl, ref])
            n += 1
        for y in ((2025, 2026) if not B.SAMPLE else (2026,)):
            p = rate_card(cl, y)
            docs_rows.append([os.path.relpath(p, B.OUT), f"cennik_{y}", cl, cennik(cl, y)["id"]])
            n += 1
    if not B.SAMPLE:
        p = storage_contract()
        docs_rows.append([os.path.relpath(p, B.OUT), "umowa_skladowania", "K06", "UM/2024/11"])
        for code in ("P01", "P02", "P03", "P04", "P05", "P06"):
            p = sub_agreement(code)
            docs_rows.append([os.path.relpath(p, B.OUT), "umowa_podwykonawcza", code, ""])
        n += 7
    for p, kind, ref in claims(sample=B.SAMPLE):
        docs_rows.append([os.path.relpath(p, B.OUT), kind, "", ref])
        n += 1
    if not B.SAMPLE:
        D.write_text(os.path.join(B.V, "serwer_documentos.csv"),
                     "﻿" + D.csv_text([["file", "kind", "party", "ref"]] + sorted(docs_rows), sep=",", lineterm="\n"))
    return n
