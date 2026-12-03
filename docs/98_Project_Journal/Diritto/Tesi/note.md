Ho fatto un controllo per quanto riguarda le due versioni di DSAD.

Da quanto riportato nel repo di hf (https://huggingface.co/datasets/nct-tso/dsad) le due versioni sono prodotte dagli stessi video ma in modo divero. Nel `single organ` ci sono 11 classi, rispetto al `multi organ` che ne ha solo 7, perchè considera solo un sotto insieme.
Per quanto riguarda le mask del `single organ` sono maske binarie per un solo organo e la presenza di altri organi e indicata tramite weakly label booleani. Mentre il `multi organ` ha mask per ogni organo.

Quindi continuerei ad usare dsad `multi organ`

Per quanto riguarda lo split di dsad, il problema era nella classe `spleen` che è presente solo nel training set, mentre nel val non è presente. é contenuto in più video, ma gli autori non fanno finire nessun video nel validation e neanche nel test set.

Per CholecSeg8k le classi `Connective Tissue`, `Blood`, `Cystic Duct`, `Hepatic Vein`, `Liver Ligament` sono presenti in un solo video, tranne `Connective Tissue` che è presente in due. E per queste classe, i video finisco tutti nel training set.

Per SARRARP50 lo split era uniforme.

Quindi sia per DSAD che CholecSeg8k è necessaria la cross validation. La applico anche a SARRARP50 o non è necessario per confrontare i risultati?

Altra cosa che volevo chiedere era il modo in cui calcolavo le metriche. Usando le classi di MONAI queste vengono calcolate per frame e per ogni classe e usando l'attributo `ignore_empty=True` le classi assenti dal ground truth in un frame venivano scartate. Poi, si faceva la media sui frame e poi sulle classi.
Va bene, oppure sarebbe meglio fare un calcolo sull'intero dataset, accumulando una confusion matrix e dopo calcolando le metriche? Per le classi che sono assenti sia nel Ground truth e anche nella predizione uso valore NaN, mentre se nei casi in cui la classe è assente nel gt ma predetta, e viceversa, è meglio settare la metrica su quella classe a 0?

Per l'hd95 va bene che nel calcolo la classe mancante nella predizione da NaN oppure deve dare essere corretta con una penalità?