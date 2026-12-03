# Privacy e progettazione dei sistemi

> 06/10/2026

privacy in eu è tutelata dal **GDPR** introdotto dopo lo scandalo Canridge Analitica. il gdpr è apllicato a chiunque
il fatto che sistea un gdpr non vuol dire che elimini quelle nazionemali del paese, se sono più precise vincono quelle nazionali.

in italia questo regolamento è stato integrato e aumentato nei criteri e protezioni rispetto al GDPR, _codice privacy_
prevede anche dell eprsone che intervengono: titolare, responsbile

specifica anche come trattare i dati e equal sono i rischi di sicurezza

a questo regolamento del 2016 si aggiunge l'AI Act che va a prevedere nuove msure per il trattamento dei dati per i sistemi di ai.

## cosa protegge?

- i dati personali -> dati sensibili
- condizioni personali -> dati sensibilissimi
- idee politiche, iscrizione al partito
- opinioni religiose
- orientamento sessuale
- genere
- etnia

perchè possono influenzare nelle scelte e tramite i sistemi di ai si possono risalre alle persone incorciando i dati (identificazione).

## come

- l'anonimizzazione rimozioni delle informazioni personali
- pseudo-anonimizzazioe che ocopre i dati sensibili  direttamente ascrivibili ad una perosna che possa far rilarile ad essa, mantenendo solo le informazioni sensibili allo scopo necessario

## chi può trattare i dati

- il "propritario" dei dati, l'interesaro che può opporsi all'utilizzo dei dati o dare l'accesso per l'utilizzo. il conseso viene fornito a 
  - **titolare**, colui che ottiene i dati a cui diamo il conseso
  - **responavilie** colui che tratta effettimvmente i dati
  - *DPO* (Data Protection Office) colui che seorvegli al buona gestuone della privacy (azienda, vita peronale dei una perosnae ecc). generalmente esterna all'azienda che da onsigli per la gestione dei dati e sorveglia il comportamento per la gestione dei dati. deve avvertire la polizia postale e al garante della privacy che dia notizia la pubblico e adottare le misure necesari eper il rispristino della condondzione normale.

> Data breach = fuga di dati

### titolare del trattamento

colui che riceve i dati e e stabilisce che i dati vengano trattati in un data maniera. deve speciaficare anche quali dati deve raccolgliere, lo scopo, la durata di conervazione dei dati (no infinito), . 

non sempre avviene questo => ulteriori figure di controllo.

per casi su grandi numeri (statistica su grandi numeri) il garante può dare il permesso la raccolta dati tramite pubblicazione su sito del garante della privacy specificando ceìh verranno analizzati in maniera aggragta e anonima, senza il necesssario consenso di ogni singolo

### respnsabile

colui che tratta i dat per conto del titolare (anche infermiera che ricorda al dottore degli appuntamnei, stati di salute ecc)
si piò anche definire un sub responsabile.

per autorizzare il trattamento ci deve essere un contratto in forma di consenso, deve prevedere le stesse cose previste er il titolare + misure di siurezza/cancellazione, se uno cambia idea

### DPO

elemnto estermo ma può essere amche interno all'organizzazione, essendo divento obbligatorio è nata una professione apposita.
responsabilià civile e penale.
ha dei compiti proattivi.. (vedi prima)

verificare se tutto funzioni correttamento se è stato previsto modalità di azioni per data breach, problemi vari ecc
implentere tutte le misuredi sicurezza non vuol dire obv che l'attaccco non può avvenire. se c'è un punto debole il DPO è respondabile

DPIA (Data Protection Impact Assestment)


--

le persone autorizzati devono operate sotto l'autoritò dei dati eistruzinoni documentate.
separare gli ambienti per limitare la diffusione dei dati (file excel che conserva tutti i dati)

## basi giuridiche 

### consenso

scelta libera, senza pagamento, senza condizioni, _informato_ specifcare per quali tipo di relazione si da il consenso. riguarda il dato sia la raccolta delle informazioni (evitare indagini occulte per la raccolta dati). possiblità di recedere dal fornire i dati... rifiutare a dati i dati ad un professionista lui ha il diritto di non accogliere come cliente

### contratto

regola la modalità di gestiond ei dati e tutte le misure e blablabla

### obbligo legale

### compito pubblico 

devono raccogliere dati (anagrafe)

### interesse legittimo

necessitò di raccolta dat per tutela delle persone (covid, bilanciamento con il diritto alla salute).

### interessi vitali

per proteggere la vita o l'incolumità, obv non da chiunque e non per qualunque ragione.
deve anche evitare di andare contro l'AI ACT, per attacchi terroristic si, altrimenti è violazione della privacy

> art. 9
> salute, biometria, origini etnica, convinzioni, fati genetici e altro che reichiede una specifica condizione di trattamento

> art. 10
> dati relative alle condanne penali e reati

!!!note per gli ingegnere
    un infernza può rivelare una caratteristica semsibile acnhe se l'utente non ha concesso l'accesso.
    incrocio dati per risolavire all persona (re-identificazione)
    law-by-design

## Trasparenza

l'utente deve capire chi userà i dai, come vengono raccolti, conservati, come recedere dal consenso, infomato di eventiali data breach

## Consenso

(slide)
il dato, se il soggetto non è in grado di fornire il conseso, si nominano tutori, o sono i genitori, la persona più vicina

## accountability (responsabiltà)

decisionei che riguardano la gestione dei dati.

!!!note per il software
    procedure, test, log, decisioni architetturalei che devono essere fatti in rispetto al regolamento in atto documentano il tutto
    provarea a mettere anche in crisi il sistema

l'approccio deve essere sempte basato sul rischio

contesto->trattamento->impatto->misure poste in essere-> rischio residuo

**privacy by design** -> entra nei requisiti, architettura ecc
**privacy by default** -> cautele minime previste dal GDPR

## controllo lungo il ciclo di vita di sviluppo

requisiti->progetto->sviluppo e test->rilascio->esercizion

> 07/10/2026

## obiettivi dell sicurezza

- riservatezza dei dati -> deve essere mantenuto segreto
- integtità dei dati -> sia ancora valido... non deve essere manipolato per potere raffronzarae una tesi opposta (allucinazioni per gli llm)
- disponibilità e resilienza -> in caso di attacco il sistema deve essere impostato per poter riprendere a funzionare nel minor tempo posssibile

le musire prese per poter garantire ciò:

- accesso: autenticazione, autorizzazione, minimo privilegio e revisone periodico degli account, log di acceso, doppia autenticazione
- protezione deu dati: cifratura, pseudoanonimizzazione per impedire la re-identificazione della persona
- continutià: backup, ripristino, ridondanza
- controllo: log, monitoreaggio ecc, report annuale al DPO di tutto ciò che è suscceso ai dati, attacchi ecc

## valutazione di impatto

-> DPIA == pubblicazione online sul sito dll'interessato che descrive il trattamento  dei dati, necessità, valutazione dei rischi... (quello che dicevamo ieri) per la necessità di fare ricerche su grandi numeri. non è necessario il consenso perchè è il grante della privacy dopo aver fatto le dovute verifiche, accertamenti a condere il consenso per i cittadini.

nel dpia bisona spiega:
- dait
- model
- contesto d'uso
- misure

(blabla le solite cose)
 violazione dei dati personali:> riservatezza, intergrità, disponibilità dei dati


## data breach

> accesso non autorizzato con o no fuori uscita di dati, riscatto ecc

entro 72h deve essere notificato il garante (troppo, ma si tengono conto dei festivi ecc...). se ci sono i presupposti notificare subito elese "penale"
spesso sono gli utenti ad accorgerse per prima e a notificare.
appena reivelato io danno, limitare accesdso per limitre il danno, e valitare il danno subito, se pagare il riscatto richiesto oppure no.
pagare il riscatto è reato ci si deve rivolgere alla polizia o chi di competente per avere l'autorizzazione, contrattazoni, valutazioni eccc

### diritti dell'interessato

- infomazione-> conoscere il trattamento (pesudo->chiavelettura-> conoscena)
- accesso->(pesudo->chiavelettura-> conoscena), log anche delle motifiche di chi fa la rettifica oltre che alla modifica
- rettifica

- cancellazone
- limitazioen-> sospernde alcuni ultizzi
- opposizione-> su ciò che viene da dati (rimozione foto da google maps di persone)

(traccaire arche queste)

- **portabilità**->ricevere e trsferire determinati dati (collegamento con data act e data governce act), possiblià dirichiedere di ottenere i dati alle proprie informazioni in un formato comprensibile per farci quel che si voglia.
- decisioni automatizzare->art. 22, al vertice deve esserci sempre una persona

> art. 22
> 

## segreti commerciali e diritti altri

aprotegge amche le info aziendali, segreti commerciali, brevetti ecc
questi dati se inseriti in un archivio devono essere protetti e ci deve essere un bilanciamento fra quello che può essere posto in capo al datore di lavore e quello che deve fa parte della sfera persona della persona.

## violazione del gprd

deve essere disposto un risarcimemnet dall'autorià garante e se il danneggiato può portare in questione in tribunale per impuganre il caso. (caso boccia)
sanzioni amministrative -> fino a 4% del fatturato dell'impresa per quelle fino a 20M per quelle fino a 10M fino al 2%. quindi la sanzione è proporzionata sia al danno che alla grandezza dell'azienda

## garante iprivacy italiana

gpa-> ha un computo attivo, valuta caso pe caso, dare sanzione. tutti possimao interperlarlo

## edpb

quello europeo, ha funzioene di raccordo.. da consigli su come trattare i casi, trattare casi transfrontalieri, promuove l'applicaszione dlele liner guida

## certitificazione rispetto al gdpr

bollin digitale accertato da un ente terz che dimostra che l'azienda rispetti il gdpr, ma obv non esenta da responsabilità
può essere apposata attarverso unsingillo europeo

## CASO GOOGLE

diritto all'oblio -> base del gdpr

il diritto di riservatezza digitale viene fuori da un caso spagnolo.
(1998-2010) costeja era fallito -> annuncio pubblico -> ripiana tutti i debiti -> torna in bonis (ripaga tutti i debiti) dopo 10 anni -> MA ancora ci sonoa rtificoli su web sul suo fallimento

!!!warning nodo giuridico
    una notizia puà restare lecitamente online, ma deve esser sempre reperibile digitando il nome dellea persna?

doppio esito:

- la vanguardia -> resta la pubblicazione, assolata
- google -> doveva deindicizzare -> colpevole

!!!note deindicizzaione != cancellazione della fonte

> art. 17 - diritto all'oblio
> cancellazione dei dati se la situazioen cambia, viene revocato il consenso, dati trattati in modo illecito 
> obbligo legale e cancellazione , dati che riguardano i minori

eccezioni: per obblighi di leggerm libertà di informazione o difesa in giudizio

## CASO MILANO 

> classaction -> azione di massa che hanno la stessa problematica, vantano gli stessi diritti verso un persona fisica/giuridica

algopolio

Le principali violazioni contestate sono quattro:

1. Impossibilità di allegare prove

La procedura Google non consente di inviare documenti utili a dimostrare la falsità, l’inattualità o l’illiceità dei contenuti da deindicizzare, svuotando di fatto il diritto all’oblio.
    

2. Assenza di valutazione individualizzata

Le risposte sono standardizzate, impersonali, identiche e prive di qualsiasi riferimento al caso concreto; Google non compie alcun bilanciamento tra diritti contrapposti, come imposto dagli art. 17 e 21 GDPR.

3. Mancanza di motivazione e di contraddittorio

Google non spiega perché rigetta le richieste e non offre alcun interlocutore umano, suggerendo una procedura interamente automatizzata in possibile violazione dell’art. 22 GDPR.​

4. Mancata rimozione completa degli URL

Google non elimina tutti gli URL collegati né le varianti equivalenti, compromettendo l’effettività del diritto all’oblio.


non è volta ad un risarcimento dati, ma a bloccare un sistema sbagliato di trattamento dati

non c'è una domanda di indennizzo -> volevono modificare la gestione dei dati online per tutelare tuttle le persone -> potrebbe avere un impatto globale
