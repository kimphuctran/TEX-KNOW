'use strict';

// The HTML supplies the English source. Translate only existing static text nodes.
window.TexI18n = (() => {
  const copy = {
    "Testable Experiments & Knowledge · Policy replay": ["Testable Experiments & Knowledge · Simulation de la stratégie", "Testable Experiments & Knowledge · Strategie naspelen", "Testable Experiments & Knowledge · Mô phỏng quy tắc"],
    "← Knitting lab": ["← Laboratoire de tricotage", "← Breilab", "← Phòng thí nghiệm dệt kim"],
    "Which panel should the team open?": ["Quel dossier l’équipe doit-elle ouvrir ?", "Welk dossier moet het team openen?", "Nhóm nên mở hồ sơ nào?"],
    "Testable experiments let two agents try different ways to infer fabric weight in grams per square metre (GSM). The knowledge graph specifies who can consult each record and when. Trace the policy,": ["Deux agents peuvent tester plusieurs méthodes pour estimer le grammage du tissu en grammes par mètre carré (GSM). Le graphe de connaissances définit qui peut consulter chaque dossier et à quel moment. Suivez la stratégie,", "Twee agenten testen verschillende manieren om de oppervlaktemassa van breiwerk te schatten in gram per vierkante meter (GSM). De kennisgraaf legt vast wie welk dossier wanneer mag raadplegen. Volg de strategie stap voor stap,", "Hai tác nhân có thể thử nhiều cách suy ra định lượng vải theo gam trên mét vuông (GSM). Đồ thị tri thức quy định ai được xem từng hồ sơ và vào lúc nào. Anh chị có thể theo dõi từng bước,"],
    "review the August results": ["examinez les résultats d’août", "bekijk de resultaten van augustus", "xem kết quả tháng 8"],
    "or": ["ou", "of", "hoặc"],
    "compare reference policies": ["comparez les stratégies de référence", "vergelijk de referentiestrategieën", "so sánh các quy tắc đối chiếu"],
    ".": [".", ".", "."],
    "See the transfer results": ["Consultez les résultats sur de nouvelles données", "Bekijk de resultaten op nieuwe gegevens", "Xem kết quả trên dữ liệu mới"],
    "Enable JavaScript to explore the trained policy.": ["Activez JavaScript pour explorer la stratégie apprise.", "Schakel JavaScript in om de aangeleerde strategie te verkennen.", "Bật JavaScript để khám phá quy tắc đã học."],
    "Trained team": ["Équipe entraînée", "Getraind team", "Nhóm đã huấn luyện"],
    "One-step repair": ["Amélioration en une étape", "Correctie in één stap", "Cải thiện một bước"],
    "Require construction before yarn": ["Consulter la structure avant le fil", "Structuur vóór garen", "Phải xem cấu trúc vải trước hồ sơ sợi"],
    "View ontology ↓": ["Voir l’ontologie ↓", "Bekijk de ontologie ↓", "Xem bản thể học ↓"],
    "Trace the policy": ["Suivre les décisions", "Volg de strategie", "Theo dõi từng bước"],
    "← Back": ["← Retour", "← Terug", "← Quay lại"],
    "Reset": ["Réinitialiser", "Opnieuw", "Làm lại"],
    "What would another choice cost?": ["Quel serait le coût d’un autre choix ?", "Wat zou een andere keuze kosten?", "Lựa chọn khác có tổn thất bao nhiêu?"],
    "Compare each allowed action, then follow the selected policy. Lower expected loss is better.": ["Comparez les actions autorisées, puis suivez la stratégie sélectionnée. Une perte espérée plus faible est préférable.", "Vergelijk de toegestane acties en volg daarna de gekozen strategie. Hoe lager het verwachte verlies, hoe beter.", "So sánh từng hành động được phép rồi làm theo quy tắc đã chọn. Tổn thất kỳ vọng càng thấp càng tốt."],
    "How the scores work": ["Comment lire les scores", "Hoe komen de scores tot stand?", "Cách tính điểm"],
    "The team resolves proposals in priority order. A negative margin means a feasible alternative has lower expected loss. These are July model comparisons, separate from the observed August results.": ["L’équipe arbitre les propositions selon l’ordre de priorité. Une marge négative indique qu’une autre action autorisée réduit la perte espérée. Le calcul utilise le modèle de juillet. Les résultats d’août sont évalués séparément.", "Het team behandelt de voorstellen in volgorde van prioriteit. Bij een negatieve marge heeft een haalbaar alternatief een lager verwacht verlies. Deze vergelijking berust op het julimodel. De waargenomen resultaten van augustus staan hier los van.", "Nhóm xét đề xuất theo thứ tự ưu tiên. Chênh lệch âm nghĩa là có phương án khả thi với tổn thất kỳ vọng thấp hơn. So sánh này dùng mô hình tháng 7. Kết quả tháng 8 được đánh giá riêng."],
    "Current GSM probabilities": ["Probabilités par classe de grammage", "Actuele kansen per GSM-klasse", "Xác suất hiện tại theo nhóm định lượng"],
    "Ontology": ["Ontologie", "Ontologie", "Bản thể học"],
    "/ Knitting": ["/ Tricotage", "/ Breien", "/ Dệt kim"],
    "What can each agent observe?": ["Que peut observer chaque agent ?", "Wat kan elke agent waarnemen?", "Mỗi tác nhân được quan sát những gì?"],
    "JSON-LD source ↗︎": ["Source JSON-LD ↗", "JSON-LD-bron ↗", "Nguồn JSON-LD ↗"],
    "A classifier reads each panel’s fields and reveals one predicted GSM band. The recorded GSM stays hidden until evaluation.": ["Un classifieur lit les champs de chaque dossier et indique une classe de grammage prédite. Le grammage enregistré reste masqué jusqu’à l’évaluation.", "Een classificatiemodel leest de velden van een dossier en geeft één voorspelde GSM-klasse door. De geregistreerde oppervlaktemassa blijft verborgen tot de evaluatie.", "Bộ phân loại đọc các trường của mỗi hồ sơ và chỉ trả về một nhóm định lượng dự đoán. Định lượng ghi nhận được giữ kín đến khi đánh giá."],
    "Owner": ["Responsable", "Beheerder", "Phụ trách"],
    "Panel": ["Dossier", "Dossier", "Hồ sơ"],
    "Textile concept": ["Concept textile", "Textielbegrip", "Khái niệm dệt may"],
    "Input fields": ["Champs d’entrée", "Invoervelden", "Trường đầu vào"],
    "Access or prediction": ["Accès ou prédiction", "Toegang of voorspelling", "Quyền xem hoặc dự đoán"],
    "HCLM / Human review": ["HCLM / Examen humain", "HCLM / Menselijke beoordeling", "HCLM / Con người xét duyệt"],
    "Would you approve the team policy?": ["Approuveriez-vous la stratégie de l’équipe ?", "Zou u de teamstrategie goedkeuren?", "Anh chị có phê duyệt quy tắc của nhóm?"],
    "Retrospective demo": ["Démonstration rétrospective", "Terugblik op bestaande gegevens", "Minh họa hồi cứu"],
    "The audit compares the selected policy with greedy acquisition on": ["L’audit compare la stratégie choisie à la stratégie gloutonne sur", "De audit vergelijkt de gekozen strategie met de greedystrategie op basis van", "Kiểm toán so sánh quy tắc đã chọn với quy tắc tham lam trên"],
    "August records.": ["dossiers du mois d’août.", "registraties uit augustus.", "hồ sơ tháng 8."],
    "Exploring a single path leaves this audit unchanged.": ["L’exploration d’un parcours ne modifie pas cet audit.", "Het verkennen van één beslispad heeft geen invloed op deze audit.", "Việc xem riêng một lộ trình không làm thay đổi kết quả kiểm toán này."],
    "Recorded August performance": ["Résultats observés en août", "Resultaten in augustus", "Kết quả thực tế tháng 8"],
    "Policy": ["Stratégie", "Strategie", "Quy tắc"],
    "Errors": ["Erreurs", "Fouten", "Số lỗi"],
    "Mean spend": ["Coût moyen", "Gem. kosten", "Chi phí TB"],
    "Loss J": ["Perte J", "Verlies J", "Tổn thất J"],
    "Fixed audit plan · share of disagreements": ["Plan d’audit fixe · part des désaccords examinés", "Vast auditplan · aandeel onderzochte gevallen met verschillende voorspellingen", "Kế hoạch kiểm toán cố định · tỷ lệ bất đồng được xét"],
    "Sampling and uncertainty": ["Échantillonnage et incertitude", "Steekproef en onzekerheid", "Lấy mẫu và độ bất định"],
    "Each plan samples conflicting predictions without replacement. A harm occurs when only the selected policy is wrong. A benefit occurs when only greedy is wrong. If both are wrong the difference in error is zero.": ["Chaque plan prélève sans remise des cas de désaccord. Il y a régression si seule la stratégie choisie se trompe et correction si seule la stratégie gloutonne se trompe. Si les deux se trompent, la différence d’erreur est nulle.", "Elk plan trekt zonder teruglegging een steekproef uit de gevallen waarin de voorspellingen verschillen. Als alleen de gekozen strategie ernaast zit, telt dat als een nieuwe fout. Als alleen de greedystrategie ernaast zit, telt dat als een correctie. Als beide ernaast zitten, is het verschil in fouten nul.", "Mỗi kế hoạch lấy mẫu không hoàn lại từ các dự đoán bất đồng. Một ca mất dự đoán đúng xảy ra khi chỉ quy tắc đã chọn sai. Một ca sửa đúng xảy ra khi chỉ quy tắc tham lam sai. Nếu cả hai đều sai, chênh lệch lỗi bằng không."],
    "Choose the audit size before reviewing labels. These examples do not permit extending a sample until it passes or selecting the most favourable result.": ["Fixez la taille de l’échantillon avant de consulter les étiquettes. Il est exclu d’agrandir l’échantillon jusqu’à la réussite ou de retenir le résultat le plus favorable.", "Kies de steekproefgrootte voordat u de labels bekijkt. U mag de steekproef niet uitbreiden tot de toets slaagt of achteraf het gunstigste resultaat kiezen.", "Chọn cỡ mẫu trước khi xem nhãn. Không tiếp tục lấy mẫu cho đến khi đạt hoặc chọn kết quả thuận lợi nhất sau khi xem nhãn."],
    "Approve in demo": ["Approuver dans la démo", "Goedkeuren in de demo", "Phê duyệt thử"],
    "Hold": ["Différer", "Uitstellen", "Tạm hoãn"],
    "Clear decision": ["Effacer la décision", "Besluit wissen", "Xóa quyết định"],
    "Decisions stay on this page. No approval is sent or recorded in a factory system.": ["Les décisions restent sur cette page. Aucune approbation n’est transmise ou enregistrée dans le système d’une usine.", "Uw besluit blijft op deze pagina. De demo verstuurt geen goedkeuring en legt geen besluit vast in een fabriekssysteem.", "Quyết định chỉ có hiệu lực trên trang này. Không có phê duyệt nào được gửi hoặc lưu trong hệ thống nhà máy."],
    "Reference sensitivity / Retrospective analysis": ["Sensibilité à la référence / Analyse rétrospective", "Gevoeligheid voor de referentie / Retrospectieve analyse", "Độ nhạy với quy tắc đối chiếu / Phân tích hồi cứu"],
    "Why does the bound change when predictions stay the same?": ["Pourquoi la borne change-t-elle à prédictions constantes ?", "Waarom verandert de grens als de voorspellingen gelijk blijven?", "Vì sao cận thay đổi khi dự đoán giữ nguyên?"],
    "Previously correct predictions lost": ["Prédictions correctes perdues", "Eerder juiste voorspellingen die verloren gaan", "Số dự đoán đúng trước đây bị mất"],
    "Each audit uses 25% of disagreements and a 5% error allowance.": ["Chaque audit porte sur 25 % des désaccords avec un risque d’erreur de 5 %.", "Elke audit onderzoekt 25% van de gevallen waarin de voorspellingen verschillen. De toegestane foutkans is 5%.", "Mỗi kiểm toán xét 25% số ca bất đồng với mức sai số cho phép 5%."],
    "Full count": ["Nombre observé", "Werkelijk aantal", "Số thực tế"],
    "Distance to upper bound": ["Écart à la borne supérieure", "Afstand tot de bovengrens", "Khoảng cách tới cận trên"],
    "Same access rule, three possible reference policies": ["Une règle d’accès, trois stratégies de référence", "Dezelfde toegangsregel, drie mogelijke referentiestrategieën", "Cùng quy tắc truy cập, ba phương án đối chiếu"],
    "Statistical error allowance": ["Risque d’erreur statistique", "Toegestane statistische foutkans", "Mức sai số thống kê cho phép"],
    "5% per pair": ["5 % par paire", "5% per paar", "5% cho mỗi cặp"],
    "5% across all three": ["5 % pour les trois paires", "5% voor alle drie samen", "5% cho cả ba cặp"],
    "Reference policy": ["Stratégie de référence", "Referentiestrategie", "Quy tắc đối chiếu"],
    "Reviewed": ["Cas examinés", "Onderzocht", "Đã xét"],
    "Actual harms": ["Régressions observées", "Nieuwe fouten", "Số mất thực tế"],
    "Harm bound": ["Borne des régressions", "Bovengrens nieuwe fouten", "Cận số mất"],
    "Upper loss gap": ["Borne de l’écart de perte", "Bovengrens verliesverschil", "Cận trên chênh lệch tổn thất"],
    "Result": ["Résultat", "Uitkomst", "Kết quả"],
    "What changes in each comparison?": ["Que change chaque comparaison ?", "Wat verandert er per vergelijking?", "Mỗi so sánh thay đổi điều gì?"],
    "Under the hypothetical rule the team must open construction before yarn. Recomputed greedy follows the new action menu and opens stitch first. The cached replay opens construction before yarn and supplies its result only when the old greedy tree asks for it. It requires permission to defer use of the stored result. The full posterior replay buys exactly the same panels as the cached replay and uses every observed message to classify.": ["La règle expérimentale impose d’ouvrir la structure avant le fil. La stratégie gloutonne recalculée choisit d’abord les réglages de maille. La simulation avec mémorisation ouvre la structure avant le fil, mais ne transmet le résultat que si l’ancien arbre le demande. Elle suppose que l’usage d’une information peut être différé. La simulation avec loi a posteriori complète ouvre les mêmes dossiers et utilise toutes les observations pour classer le tissu.", "Bij de hypothetische regel moet het team het dossier over de structuur openen vóór dat over het garen. De herberekende greedystrategie kiest uit de nu toegestane acties en opent eerst het steekdossier. De simulatie met tijdelijke opslag opent het structuurdossier vóór het garendossier en geeft het resultaat pas door zodra de oude beslisboom erom vraagt. Daarvoor moet uitgesteld gebruik van het opgeslagen resultaat toegestaan zijn. De simulatie met de volledige posterior opent precies dezelfde dossiers en gebruikt alle ontvangen berichten voor de classificatie.", "Theo quy tắc giả định, phải xem cấu trúc vải trước hồ sơ sợi. Quy tắc tham lam tính lại theo các lựa chọn mới sẽ mở hồ sơ vòng sợi đầu tiên. Phương án lưu tạm mở cấu trúc trước sợi nhưng chỉ cung cấp kết quả khi quy tắc cũ yêu cầu. Cách này cần được phép hoãn dùng kết quả. Phương án dùng toàn bộ hậu nghiệm mở cùng các hồ sơ và sử dụng mọi tín hiệu quan sát được để phân loại."],
    "For each comparison the audit samples one quarter of disagreements without replacement, rounded up. The full counts use all August labels for a retrospective check. Only sampled labels enter the bounds. A pair meets the checks when the upper loss gap is negative and the harm bound is within the limit. The shared plan divides 5% equally across three comparisons and then equally between each pair’s two tails.": ["Pour chaque paire, on prélève sans remise un quart des désaccords, arrondi à l’entier supérieur. Le bilan rétrospectif utilise toutes les étiquettes d’août. Seul l’échantillon sert au calcul des bornes. Il faut une borne supérieure négative pour l’écart de perte et une borne des régressions sous le seuil ou égale à celui-ci. Le plan commun répartit 5 % à parts égales entre les trois paires, puis entre les deux queues de chaque paire.", "Per vergelijking trekt de audit zonder teruglegging een steekproef van een kwart van de gevallen waarin de voorspellingen verschillen, naar boven afgerond. Voor de controle achteraf tellen alle labels van augustus mee. Alleen de labels in de steekproef bepalen de grenzen. Een paar voldoet als de bovengrens van het verliesverschil negatief is en de bovengrens van het aantal nieuwe fouten binnen de limiet valt. Het gezamenlijke plan verdeelt de foutkans van 5% gelijk over drie vergelijkingen en vervolgens per paar gelijk over beide staarten van de verdeling.", "Mỗi cặp lấy mẫu không hoàn lại một phần tư số ca bất đồng, làm tròn lên. Toàn bộ nhãn tháng 8 dùng để đối chiếu hồi cứu. Chỉ nhãn trong mẫu được dùng để tính cận. Cặp đạt khi cận trên chênh lệch tổn thất âm và cận số mất không vượt ngưỡng. Kế hoạch chung chia đều 5% cho ba cặp, rồi chia đều cho hai đuôi của mỗi cặp."],
    "Before a prospective audit, specify the policy being replaced, the sample size and the error allowance. Choosing a favourable comparison after seeing the labels invalidates that decision procedure. This analysis leaves the review above unchanged.": ["Avant l’audit, fixez la stratégie à remplacer, la taille de l’échantillon et le risque d’erreur. Choisir la référence la plus favorable après avoir vu les étiquettes invalide la procédure. Cette analyse ne modifie pas l’examen ci-dessus.", "Leg vóór een toekomstige audit vast welke strategie u vervangt, hoe groot de steekproef is en welke foutkans u toestaat. Achteraf een gunstige vergelijking kiezen op basis van de labels maakt de beslisprocedure ongeldig. Deze analyse verandert de beoordeling hierboven niet.", "Trước kiểm toán, cần ấn định quy tắc bị thay thế, cỡ mẫu và mức sai số. Chọn cách đối chiếu có lợi sau khi xem nhãn sẽ làm mất hiệu lực của quy trình. Phân tích này không thay đổi phần xét duyệt phía trên."],
    "Knitting data / Feasibility": ["Données de tricotage / Faisabilité", "Gegevens over breiwerk / Haalbaarheid", "Dữ liệu dệt kim / Tính khả thi"],
    "Can any policy keep harm at or below 2% for all three references?": ["Peut-on limiter les régressions à 2 % pour chacune des trois références ?", "Kan één strategie het aandeel nieuwe fouten voor elk van de drie referenties tot 2% beperken?", "Có quy tắc nào giữ tỷ lệ mất dự đoán đúng ở mức 2% trở xuống cho cả ba đối chiếu?"],
    "Each value is the smallest possible maximum expected harm rate across the": ["Chaque valeur minimise le taux maximal de régression attendu pour les", "Elke waarde geeft aan hoe laag het hoogste verwachte aandeel nieuwe fouten kan worden bij vergelijking met de", "Mỗi giá trị là mức mất dự đoán đúng kỳ vọng thấp nhất có thể bảo đảm trong trường hợp xấu nhất khi xét"],
    "three fixed references": ["trois références fixes", "drie vaste referenties", "ba quy tắc đối chiếu cố định"],
    ". A harm occurs when a reference gets the GSM band right and the candidate gets it wrong. We optimise a new randomised policy for each scenario, requiring construction before yarn.": [". Il y a régression si la référence prédit la bonne classe et que la stratégie candidate se trompe. Pour chaque scénario, on optimise une stratégie aléatoire sous la contrainte de consulter la structure avant le fil.", ". Een nieuwe fout ontstaat als de referentie de juiste GSM-klasse voorspelt en de kandidaat de verkeerde. Voor elk scenario optimaliseren we een nieuwe gerandomiseerde strategie die eerst de structuur en dan het garen raadpleegt.", ". Một ca mất xảy ra khi đối chiếu dự đoán đúng nhóm định lượng còn quy tắc mới sai. Mỗi kịch bản tối ưu một quy tắc ngẫu nhiên riêng, yêu cầu xem cấu trúc trước sợi."],
    "Known joint distribution": ["Loi jointe connue", "Bekende gezamenlijke verdeling", "Phân phối đồng thời đã biết"],
    "Candidate cap": ["Budget de la stratégie candidate", "Budgetlimiet voor de kandidaat", "Hạn mức của quy tắc mới"],
    "July fit": ["Ajustement de juillet", "Julimodel", "Khớp tháng 7"],
    "August": ["Août", "Augustus", "Tháng 8"],
    "August · new lots": ["Août · nouveaux lots", "Augustus · nieuwe partijen", "Tháng 8 · lô mới"],
    "Unknown dependence · full budget": ["Dépendance inconnue · budget complet", "Onbekende afhankelijkheid · volledig budget", "Phụ thuộc chưa biết · đủ ngân sách"],
    "Marginal probabilities": ["Probabilités marginales", "Marginale kansen", "Xác suất biên"],
    "July joint fit": ["Loi jointe de juillet", "Gezamenlijk model voor juli", "Khớp đồng thời tháng 7"],
    "Marginals only": ["Marginales seules", "Alleen marginale kansen", "Chỉ dùng biên"],
    "Keep July’s GSM band frequencies fixed. Each panel’s predictions within each band follow the fitted probabilities or vary within the selected range. The panels can depend on one another in any way.": ["Les fréquences des classes de juillet restent fixes. Dans chaque classe, les prédictions de chaque dossier suivent les probabilités ajustées ou varient dans la plage choisie. La dépendance entre dossiers est libre.", "De frequenties van de GSM-klassen uit juli blijven vast. Binnen elke klasse gelden voor de voorspellingen per dossier de geschatte kansen, of mogen die kansen binnen de gekozen marge variëren. De voorspellingen van verschillende dossiers mogen op elke mogelijke manier van elkaar afhangen.", "Giữ cố định tần suất nhóm định lượng của tháng 7. Trong mỗi nhóm, dự đoán của từng hồ sơ tuân theo xác suất đã khớp hoặc dao động trong khoảng đã chọn. Các hồ sơ có thể phụ thuộc tùy ý."],
    "August values use the recorded labels to optimise separately on the whole batch and on new lots. These retrospective limits cannot establish future safety. Even at or below 2%, a candidate still needs a loss comparison and an independent review.": ["Les valeurs d’août utilisent les étiquettes connues pour optimiser séparément sur le lot complet et les nouveaux lots. Ces limites rétrospectives ne garantissent pas la sécurité future. Même à 2 % ou moins, une comparaison des pertes et un examen indépendant restent nécessaires.", "Met de geregistreerde labels van augustus optimaliseren we voor de hele groep en voor de nieuwe partijen afzonderlijk. Deze grenzen gelden achteraf en bieden geen garantie voor toekomstige partijen. Ook bij 2% of minder zijn een vergelijking van het verlies en een onafhankelijke beoordeling nodig.", "Các mức tháng 8 dùng nhãn thực tế để tối ưu riêng cho toàn bộ hồ sơ và nhóm lô mới. Các cận hồi cứu không bảo đảm an toàn trong tương lai. Dù đạt 2% trở xuống vẫn phải so sánh tổn thất và xét duyệt độc lập."],
    "About the data and the two agents": ["Les données et les deux agents", "Over de gegevens en de twee agenten", "Dữ liệu và hai tác nhân"],
    "Panel classifiers use June records. The planning model uses July records. August records are held out for evaluation. The planning model combines 99% of the July empirical distribution with 1% uniform mass. Each panel reveals one model prediction among three bands, so your path can include combinations absent from July. The chosen symbols are examples, not observations from an individual order.": ["Les classifieurs utilisent les données de juin, le modèle de planification celles de juillet et l’évaluation celles d’août. Le modèle combine 99 % de la distribution empirique de juillet et 1 % de masse uniforme. Chaque dossier fournit une prédiction parmi trois classes. Certaines combinaisons peuvent être absentes des données de juillet. Les choix illustrent des parcours possibles et ne décrivent aucune commande individuelle.", "De classificatiemodellen per dossier gebruiken de registraties van juni. Het planningsmodel gebruikt die van juli. Augustus blijft gereserveerd voor de evaluatie. Het planningsmodel mengt de empirische verdeling van juli voor 99% met een uniforme verdeling voor 1%. Elk dossier levert een voorspelling in een van drie klassen. Uw pad kan dus combinaties bevatten die in juli niet voorkwamen. De gekozen symbolen zijn voorbeelden en komen niet uit één specifieke bestelling.", "Bộ phân loại được huấn luyện bằng hồ sơ tháng 6, mô hình lập kế hoạch dùng tháng 7 và tháng 8 dành để đánh giá. Mô hình kết hợp 99% phân phối thực nghiệm tháng 7 với 1% phân phối đều. Mỗi hồ sơ chỉ cho biết dự đoán một trong ba nhóm. Có thể gặp tổ hợp không xuất hiện trong tháng 7. Các lựa chọn chỉ là ví dụ, không gắn với một đơn hàng cụ thể."],
    "Agent A covers machine brand and geometry plus fabric construction. Agent B covers yarn count and composition plus stitch settings. Both use the shared history of revealed symbols. Each agent may nominate a panel or pass. When both nominate a panel, the agent with priority wins. Priority alternates after each purchase. Once opened, a panel cannot be bought again.": ["L’agent A gère la marque et la géométrie de la machine ainsi que la structure du tissu. L’agent B gère le titre et la composition du fil ainsi que les réglages de maille. Ils partagent l’historique des résultats. Chacun peut proposer un dossier ou passer. En cas de conflit, l’agent prioritaire l’emporte. La priorité alterne après chaque ouverture. Chaque dossier ne peut être ouvert qu’une seule fois.", "Agent A beheert het merk en de geometrie van de machine en de structuur van het breiwerk. Agent B beheert het garennummer, de samenstelling en de steekinstellingen. Beide agenten zien alle eerder onthulde symbolen. Elke agent mag een dossier voorstellen of passen. Bij twee voorstellen geldt dat van de agent met voorrang. Na elke aankoop wisselt de voorrang. Een geopend dossier kan niet opnieuw worden gekocht.", "Tác nhân A phụ trách nhãn hiệu, hình học máy và cấu trúc vải. B phụ trách chi số, thành phần sợi và thiết lập vòng sợi. Hai bên chia sẻ lịch sử các kết quả. Mỗi bên có thể đề xuất hồ sơ hoặc bỏ lượt. Nếu cùng đề xuất, bên có quyền ưu tiên được chọn. Quyền này luân phiên sau mỗi lần mở. Mỗi hồ sơ chỉ mở một lần."],
    "The trained team uses cooperative multi-agent reinforcement learning (MARL). The repair makes a single policy-improvement sweep using the trained team’s continuation values. One agent nominates the resulting panel and the other passes, or both pass to stop. After that change we recompute every comparison with the repaired continuation. Further improvements may still be possible.": ["L’équipe utilise l’apprentissage par renforcement multi-agent coopératif (MARL). L’amélioration effectue une seule mise à jour à partir des valeurs de continuation de l’équipe entraînée. Un agent propose le dossier et l’autre passe, ou les deux passent pour s’arrêter. Les comparaisons sont ensuite recalculées avec la stratégie révisée. D’autres améliorations restent possibles.", "Het team leert samenwerken via multi-agent reinforcement learning (MARL). Eén verbeteringsronde gebruikt de verwachte vervolgwaarden van het getrainde team. Eén agent stelt het gekozen dossier voor en de andere past, of beide passen om te stoppen. Vervolgens berekenen we alle vergelijkingen opnieuw met de verbeterde vervolgstrategie. Verdere verbetering blijft mogelijk.", "Nhóm dùng học tăng cường đa tác nhân hợp tác (MARL). Bước cải thiện duy nhất dựa vào giá trị tiếp diễn của nhóm đã huấn luyện. Một bên đề xuất hồ sơ, bên kia bỏ lượt, hoặc cả hai cùng dừng. Sau đó mọi so sánh đều được tính lại với quy tắc mới. Vẫn có thể cải thiện thêm."],
    "The goal is to recover a recorded fabric specification. Panel costs are experimental budget units. Output bands use thresholds of 140 and 200 g/m². The audit applies only to the recorded August batch.": ["Le but est de retrouver une spécification textile enregistrée. Les coûts sont exprimés en unités de budget expérimentales. Les seuils de grammage sont de 140 et 200 g/m². L’audit porte uniquement sur les données enregistrées en août.", "Het doel is om een geregistreerd kenmerk van het breiwerk te achterhalen. De dossierkosten zijn experimentele budgeteenheden. De klassengrenzen liggen bij 140 en 200 g/m². De audit geldt alleen voor de onderzochte registraties uit augustus.", "Mục tiêu là khôi phục thông số vải đã ghi nhận. Chi phí tính theo đơn vị ngân sách thử nghiệm. Ngưỡng phân nhóm là 140 và 200 g/m². Kiểm toán chỉ áp dụng cho dữ liệu tháng 8 đã ghi nhận."],
    "Source · T. Ahmed,": ["Source · T. Ahmed,", "Bron · T. Ahmed,", "Nguồn · T. Ahmed,"],
    "Knitting-dataset, version 1": ["Knitting-dataset, version 1", "Knitting-dataset, versie 1", "Knitting-dataset, phiên bản 1"],
    "Knitting lab": ["Laboratoire de tricotage", "Breilab", "Phòng thí nghiệm dệt kim"],
    "Policy and access rule": ["Stratégie et règle d’accès", "Strategie en toegangsregel", "Quy tắc và quyền truy cập"],
    "Panel outcomes": ["Résultats des dossiers", "Uitkomsten per dossier", "Kết quả từng hồ sơ"],
    "Panel ownership, textile concepts, inputs and predicted values": ["Responsables, concepts textiles, entrées et valeurs prédites", "Dossierbeheerders, textielbegrippen, invoer en voorspelde waarden", "Bên phụ trách, khái niệm dệt may, đầu vào và dự đoán"],
    "Fixed repaired candidate compared with three reference policies requiring construction before yarn": ["Comparaison de la stratégie améliorée avec trois références imposant la structure avant le fil", "Eén vaste verbeterde strategie vergeleken met drie referentiestrategieën die eerst de structuur en dan het garen raadplegen", "So sánh quy tắc đã cải thiện cố định với ba quy tắc yêu cầu xem cấu trúc trước sợi"],
    "Language": ["Langue", "Taal", "Ngôn ngữ"],
    "Machine": ["Machine", "Machine", "Máy dệt"],
    "Construction": ["Structure", "Structuur", "Cấu trúc"],
    "Yarn & composition": ["Fil et composition", "Garen en samenstelling", "Sợi và thành phần"],
    "Stitch": ["Maille", "Steek", "Vòng sợi"],
    "Knitting machine configuration": ["Configuration de la machine à tricoter", "Configuratie van de breimachine", "Cấu hình máy dệt kim"],
    "Fabric structure": ["Structure du tissu", "Structuur van het breiwerk", "Cấu trúc vải"],
    "Yarn specification": ["Caractéristiques du fil", "Garenspecificaties", "Thông số sợi"],
    "Stitch settings": ["Réglages de maille", "Steekinstellingen", "Thiết lập vòng sợi"],
    "brand": ["marque", "merk", "hãng máy"],
    "machine": ["machine", "machine", "thông số máy"],
    "construction": ["structure", "structuur", "cấu trúc"],
    "yarn": ["titre du fil", "garennummer", "chi số sợi"],
    "composition": ["composition", "samenstelling", "thành phần"],
    "stitch": ["maille", "steek", "vòng sợi"],
    "Stop": ["Arrêt", "Stoppen", "Dừng"],
    "Repair": ["Amélioration", "Na correctie", "Đã cải thiện"],
    "Greedy": ["Gloutonne", "Greedy", "Tham lam"],
    "already open": ["déjà ouvert", "al geopend", "đã mở"],
    "requires {0}": ["ouvrir {0} d’abord", "eerst {0} openen", "cần mở {0}"],
    "and": ["et", "en", "và"],
    "over budget": ["budget dépassé", "boven budget", "vượt ngân sách"],
    "Blocked": ["Bloqué", "Geblokkeerd", "Bị chặn"],
    "Requested": ["Demandé", "Aangevraagd", "Được yêu cầu"],
    "Available": ["Disponible", "Beschikbaar", "Có thể mở"],
    "Agent {0}": ["Agent {0}", "Agent {0}", "Tác nhân {0}"],
    "Concept": ["Concept", "Begrip", "Khái niệm"],
    "Inputs": ["Entrées", "Invoer", "Đầu vào"],
    "Controls {0}": ["Gère {0}", "Beheert {0}", "Phụ trách {0}"],
    "Priority": ["Prioritaire", "Voorrang", "Ưu tiên"],
    "Second": ["En second", "Tweede", "Thứ hai"],
    "Pass turn": ["Passe", "Past", "Bỏ lượt"],
    "Proposes": ["Propose", "Vraagt om", "Đề xuất"],
    "Veto": ["Exclu", "Uitgesloten", "Loại"],
    "Chosen": ["Choisi", "Gekozen", "Đã chọn"],
    "The alternative has lower expected loss.": ["L’autre option a une perte espérée plus faible.", "Het alternatief heeft een lager verwacht verlies.", "Phương án khác có tổn thất kỳ vọng thấp hơn."],
    "The chosen action has lower expected loss.": ["L’action choisie a une perte espérée plus faible.", "De gekozen actie heeft een lager verwacht verlies.", "Phương án đã chọn có tổn thất kỳ vọng thấp hơn."],
    "The two choices tie.": ["Les deux options sont à égalité.", "Het verwachte verlies is gelijk.", "Hai phương án ngang nhau."],
    "Best alternative − chosen": ["Meilleure alternative − choix retenu", "Beste alternatief − gekozen actie", "Phương án thay thế tốt nhất − phương án đã chọn"],
    "versus": ["contre", "tegenover", "so với"],
    "Open {0}": ["Ouvrir le dossier {0}", "Open {0}", "Mở hồ sơ {0}"],
    "Predict {0} g/m²": ["Prédiction {0} g/m²", "Voorspelling {0} g/m²", "Dự đoán {0} g/m²"],
    "Panel {0} · cost {1}": ["Dossier {0} · coût {1}", "Dossier {0} · kosten {1}", "Hồ sơ {0} · chi phí {1}"],
    "Choose the panel’s prediction": ["Choisissez la prédiction du dossier", "Kies de voorspelling van het dossier", "Chọn dự đoán của hồ sơ"],
    "Pass": ["Réussi", "Geslaagd", "Đạt"],
    "Fail": ["Échec", "Niet geslaagd", "Không đạt"],
    "{0} plan": ["Plan à {0}", "Steekproef van {0}", "Kế hoạch {0}"],
    "Upper loss gap vs greedy": ["Borne de l’écart de perte avec la stratégie gloutonne", "Bovengrens verliesverschil t.o.v. greedy", "Cận trên chênh lệch tổn thất so với tham lam"],
    "Must be below zero": ["Doit être négative", "Moet negatief zijn", "Phải âm"],
    "Upper harm rate": ["Borne du taux de régression", "Bovengrens aandeel nieuwe fouten", "Cận trên tỷ lệ mất"],
    "At most {0} of all August cases": ["Au plus {0} des cas d’août", "Hoogstens {0} van alle gevallen in augustus", "Tối đa {0} tổng số ca tháng 8"],
    "Eligible for human review": ["Admissible à un examen humain", "Klaar voor menselijke beoordeling", "Đủ điều kiện để con người xét duyệt"],
    "Blocked · keep the greedy policy": ["Refus · conserver la stratégie gloutonne", "Geblokkeerd · behoud de greedystrategie", "Không đạt · giữ quy tắc tham lam"],
    "A human reviewer must still decide.": ["La décision finale revient à la personne chargée de l’examen.", "De beoordelaar moet nog een besluit nemen.", "Người xét duyệt vẫn phải đưa ra quyết định."],
    "Approval is unavailable because at least one check failed.": ["L’approbation est impossible car au moins un contrôle a échoué.", "Goedkeuring is niet mogelijk omdat minstens één toets niet is geslaagd.", "Không thể phê duyệt vì ít nhất một điều kiện không đạt."],
    "Demo decision · Approved by reviewer.": ["Simulation · Approbation accordée.", "Demo · De beoordelaar heeft de strategie goedgekeurd.", "Quyết định thử · Người duyệt đã phê duyệt."],
    "Demo decision · Held for further review.": ["Simulation · Décision différée pour examen complémentaire.", "Demo · Besluit uitgesteld voor nader onderzoek.", "Quyết định thử · Tạm hoãn để xem xét thêm."],
    "Original greedy": ["Stratégie gloutonne initiale", "Oorspronkelijke greedystrategie", "Tham lam ban đầu"],
    "Recomputed greedy": ["Stratégie gloutonne recalculée", "Herberekende greedystrategie", "Tham lam tính lại"],
    "Cached replay": ["Simulation avec mémorisation", "Simulatie met tijdelijke opslag", "Mở lại có lưu tạm"],
    "Full posterior replay": ["Loi a posteriori complète", "Simulatie met volledige posterior", "Dùng toàn bộ hậu nghiệm"],
    "Meets both": ["Deux critères satisfaits", "Voldoet aan beide", "Đạt cả hai"],
    "Harm too high": ["Trop de régressions", "Te veel nieuwe fouten", "Mất quá nhiều"],
    "Gap ≥ 0": ["Écart ≥ 0", "Verschil ≥ 0", "Chênh lệch ≥ 0"],
    "{0} of {1}": ["{0} sur {1}", "{0} van {1}", "{0} trên {1}"],
    "{0} actual · {1} bound": ["{0} observées · borne {1}", "Waargenomen {0} · bovengrens {1}", "Thực tế {0} · cận {1}"],
    "Limit · {0} cases": ["Limite · {0} cas", "Limiet · {0} gevallen", "Ngưỡng · {0} ca"],
    "The {0}-case increase = {1} + {2}": ["Hausse de {0} cas = {1} + {2}", "Toename met {0} gevallen = {1} + {2}", "Tăng {0} ca = {1} + {2}"],
    "Why did the harm bound rise from {0} to {1}?": ["Pourquoi la borne des régressions passe-t-elle de {0} à {1} ?", "Waarom steeg de bovengrens van het aantal nieuwe fouten van {0} naar {1}?", "Vì sao cận số ca mất tăng từ {0} lên {1}?"],
    "Exact": ["Exactes", "Exact", "Chính xác"],
    "panel": ["dossier", "dossier", "hồ sơ"],
    "panels": ["dossiers", "dossiers", "hồ sơ"],
    "percentage point": ["point de pourcentage", "procentpunt", "điểm phần trăm"],
    "percentage points": ["points de pourcentage", "procentpunt", "điểm phần trăm"],
    "Only stopping is feasible. All four panels are open.": ["Seul l’arrêt est possible. Les quatre dossiers sont ouverts.", "Alle vier de dossiers zijn open. Alleen stoppen is nog mogelijk.", "Chỉ có thể dừng. Cả bốn hồ sơ đều đã mở."],
    "{0} of {1} left": ["Reste {0} sur {1}", "Nog {0} van {1} over", "Còn {0} trên {1}"],
    "Both agents pass. The most probable band becomes the prediction.": ["Les deux agents passent. La classe la plus probable est retenue.", "Beide agenten passen. De meest waarschijnlijke klasse wordt de voorspelling.", "Cả hai bỏ lượt. Chọn nhóm có xác suất cao nhất làm dự đoán."],
    "Agent {0} passes. Agent {1} nominates the panel.": ["L’agent {0} passe. L’agent {1} propose le dossier.", "Agent {0} past. Agent {1} stelt het dossier voor.", "Tác nhân {0} bỏ lượt. Tác nhân {1} đề xuất hồ sơ."],
    "Agent {0} nominates the panel. The other agent passes.": ["L’agent {0} propose ce dossier. L’autre agent passe.", "Agent {0} stelt het dossier voor. De andere agent past.", "Tác nhân {0} đề xuất hồ sơ. Tác nhân còn lại bỏ lượt."],
    "Both agents nominate a panel. Agent {0} has priority.": ["Les deux agents font une proposition. L’agent {0} a la priorité.", "Beide agenten stellen een dossier voor. Agent {0} heeft voorrang.", "Cả hai cùng đề xuất. Tác nhân {0} được ưu tiên."],
    "Use Back to try another prediction or Reset to return to the start.": ["Choisissez Retour pour essayer une autre prédiction ou Réinitialiser pour recommencer.", "Kies Terug voor een andere voorspelling of Opnieuw om van voren af aan te beginnen.", "Chọn Quay lại để thử dự đoán khác hoặc Làm lại để về đầu."],
    "Each symbol is a model prediction. Select one to reveal the next decision.": ["Chaque symbole est une prédiction du modèle. Choisissez-en un pour voir la décision suivante.", "Elk symbool is een modelvoorspelling. Kies er een om de volgende beslissing te zien.", "Mỗi ký hiệu là một dự đoán của mô hình. Chọn một để xem quyết định tiếp theo."],
    "No July records match this path. These probabilities come entirely from the uniform smoothing model.": ["Aucun dossier de juillet ne correspond à ce parcours. Les probabilités proviennent uniquement du lissage uniforme.", "Geen enkele registratie van juli volgt dit pad. Deze kansen komen volledig uit de uniforme verdeling waarmee het model is afgevlakt.", "Không có hồ sơ tháng 7 phù hợp với lộ trình này. Các xác suất hoàn toàn đến từ thành phần làm trơn đều."],
    "All three policies use the base access rules.": ["Les trois stratégies suivent les règles d’accès initiales.", "Alle drie de strategieën volgen de oorspronkelijke toegangsregels.", "Cả ba quy tắc dùng quyền truy cập ban đầu."],
    "Base case. Any unopened panel is available. Try the hypothetical rule to compare policies.": ["Cas de base. Tout dossier encore fermé est disponible. Essayez la règle expérimentale pour comparer les stratégies.", "Basisscenario. Elk ongeopend dossier is beschikbaar. Probeer de hypothetische regel om de strategieën te vergelijken.", "Trường hợp cơ sở. Mọi hồ sơ chưa xem đều có thể mở. Hãy thử quy định giả định để so sánh."],
    "Hypothetical rule on. We recomputed all three policies on the same records. Changing the rule resets the path and review.": ["Règle expérimentale activée. Les trois stratégies sont recalculées sur les mêmes données. Un changement réinitialise le parcours et l’examen.", "De hypothetische regel is actief. We hebben de drie strategieën opnieuw berekend met dezelfde gegevens. Als u de regel wijzigt, beginnen het pad en de beoordeling opnieuw.", "Đã bật quy định giả định. Cả ba quy tắc được tính lại trên cùng dữ liệu. Đổi quy định sẽ đặt lại lộ trình và quyết định xét duyệt."],
    "One coordinated update uses July loss estimates to revise the team’s proposals. Scores use the revised policy.": ["Une mise à jour coordonnée révise les propositions à partir des pertes estimées en juillet. Les scores utilisent la stratégie révisée.", "In één gezamenlijke stap passen de agenten hun voorstellen aan op basis van het geschatte verlies in juli. De scores gelden voor de verbeterde strategie.", "Bước cập nhật phối hợp dùng ước lượng tổn thất tháng 7 để sửa đề xuất của nhóm. Điểm được tính theo quy tắc đã sửa."],
    "Each agent learns which panel to request or when to pass. Try the one-step repair to compare their joint decision.": ["Chaque agent apprend quel dossier demander ou quand passer. Essayez l’amélioration en une étape pour comparer la décision commune.", "Elke agent leert welk dossier hij moet aanvragen en wanneer hij moet passen. Probeer de correctie in één stap om de gezamenlijke beslissing te vergelijken.", "Mỗi tác nhân học cách chọn hồ sơ hoặc bỏ lượt. Hãy thử cải thiện một bước để so sánh quyết định chung."],
    "The base model has no prerequisites. A panel must be unopened, affordable and requested by its owner. Stopping is always allowed.": ["Le modèle de base n’impose aucun préalable. Le dossier doit être fermé, abordable et demandé par son responsable. L’arrêt est toujours autorisé.", "Het basismodel legt geen volgorde op. Een dossier moet ongeopend zijn, binnen het budget passen en door de beheerder worden aangevraagd. Stoppen mag altijd.", "Mô hình cơ sở không quy định thứ tự. Hồ sơ phải chưa mở, đủ ngân sách và do bên phụ trách yêu cầu. Luôn có thể dừng."],
    "Reference comparison unavailable. Check that the matching reference-data.js is present.": ["Comparaison indisponible. Vérifiez le fichier reference-data.js correspondant.", "De vergelijking met referenties is niet beschikbaar. Controleer of de bijbehorende versie van reference-data.js aanwezig is.", "Không thể so sánh. Kiểm tra tệp reference-data.js tương ứng."],
    "Feasibility results unavailable. Check that the matching frontier-data.js is present.": ["Résultats indisponibles. Vérifiez le fichier frontier-data.js correspondant.", "De haalbaarheidsresultaten zijn niet beschikbaar. Controleer of de bijbehorende versie van frontier-data.js aanwezig is.", "Không có kết quả khả thi. Kiểm tra tệp frontier-data.js tương ứng."],
    "The replay could not load. Check that the matching team-data.js and ontology-data.js are present.": ["Impossible de charger la simulation. Vérifiez les fichiers team-data.js et ontology-data.js correspondants.", "De simulatie kon niet worden geladen. Controleer of de bijbehorende versies van team-data.js en ontology-data.js aanwezig zijn.", "Không tải được mô phỏng. Kiểm tra tệp team-data.js và ontology-data.js tương ứng."]
  };
  const narrative = {
    prerequisite: [
      'Any construction prediction unlocks yarn. This hypothetical rule reduces feasible histories from {0} to {1}. It implies no causal link between panels.',
      'Toute prédiction de structure débloque le fil. Cette règle expérimentale réduit les historiques possibles de {0} à {1}. Elle n’implique aucun lien causal entre les dossiers.',
      'Elke voorspelling uit het structuurdossier geeft toegang tot het garendossier. Door deze hypothetische regel daalt het aantal mogelijke beslispaden van {0} naar {1}. De regel veronderstelt geen oorzakelijk verband tussen de dossiers.',
      'Mọi dự đoán về cấu trúc đều mở quyền xem sợi. Quy định giả định này giảm số lịch sử khả thi từ {0} xuống {1}. Quy định không hàm ý quan hệ nhân quả giữa các hồ sơ.'
    ],
    excluded: [
      'With the original access rules, {0} would give an expected loss of {1}. The prerequisite rules it out here.',
      'Avec les règles initiales, le dossier {0} donnerait une perte espérée de {1}. Le préalable exclut cette option ici.',
      'Onder de oorspronkelijke toegangsregels zou {0} een verwacht verlies van {1} opleveren. De nieuwe voorwaarde sluit die keuze hier uit.',
      'Theo quy định ban đầu, tổn thất kỳ vọng khi chọn {0} là {1}. Điều kiện tiên quyết hiện không cho phép lựa chọn này.'
    ],
    support: [
      '{0} matching July records. Probabilities include 1% uniform smoothing in the joint model.',
      'Dossiers de juillet correspondants · {0}. La loi jointe inclut 1 % de masse uniforme pour le lissage.',
      'Overeenkomende registraties uit juli · {0}. Het gezamenlijke model mengt 1% uniforme kansmassa bij om de kansen af te vlakken.',
      'Có {0} hồ sơ tháng 7 phù hợp. Mô hình đồng thời sử dụng 1% phân phối đều để làm trơn xác suất.'
    ],
    sample: [
      'Reviewed {0} of {1} disagreements. Observed {2} harms and {3} benefits. The batch bounds allow at most {4} harms and at least {5} benefits.',
      'Sur {1} désaccords, {0} ont été examinés. On observe {2} régressions et {3} corrections. Les bornes pour le lot indiquent au plus {4} régressions et au moins {5} corrections.',
      'Van de {1} gevallen met uiteenlopende voorspellingen zijn er {0} onderzocht. De steekproef telt {2} nieuwe fouten en {3} correcties. Volgens de grenzen zijn er in de hele groep ten hoogste {4} nieuwe fouten en ten minste {5} correcties.',
      'Đã xét {0} trên {1} ca bất đồng. Mẫu có {2} ca mất dự đoán đúng và {3} ca sửa đúng. Theo các cận, toàn bộ lô có tối đa {4} ca mất và tối thiểu {5} ca sửa đúng.'
    ],
    reviewRule: [
      'With construction required before yarn, greedy errors rise from {0} to {1}. The repaired policy keeps the same predictions but opens one extra panel on {2} records.',
      'Si la structure doit précéder le fil, les erreurs de la stratégie gloutonne passent de {0} à {1}. La stratégie améliorée conserve ses prédictions mais ouvre un dossier de plus dans {2} cas.',
      'Als de structuur vóór het garen moet worden bekeken, stijgt het aantal fouten van de greedystrategie van {0} naar {1}. De verbeterde strategie geeft dezelfde voorspellingen als voorheen, maar opent in {2} gevallen één extra dossier.',
      'Khi phải xem cấu trúc trước sợi, số lỗi của quy tắc tham lam tăng từ {0} lên {1}. Quy tắc đã cải thiện giữ nguyên dự đoán nhưng mở thêm một hồ sơ cho {2} trường hợp.'
    ],
    delta: [
      '{0} minus greedy · {1}. Loss J is the error rate plus {2} times mean spend.',
      '{0} moins la stratégie gloutonne · {1}. La perte J est le taux d’erreur augmenté de {2} fois le coût moyen.',
      'Verschil in verlies ({0} − greedy) · {1}. Het verlies J is de fractie onjuiste voorspellingen plus {2} maal de gemiddelde kosten.',
      '{0} trừ quy tắc tham lam · {1}. Tổn thất J bằng tỷ lệ lỗi cộng {2} lần chi phí trung bình.'
    ],
    references: [
      'The repaired policies made identical predictions on all {0} August records. Requiring construction before yarn changed greedy’s prediction on {1} records. A harm occurs when the repair is wrong and its reference is right.',
      'Les stratégies améliorées donnent les mêmes prédictions pour les {0} dossiers d’août. Exiger la structure avant le fil modifie la prédiction gloutonne dans {1} cas. Il y a régression si la stratégie améliorée se trompe et que la référence a raison.',
      'De verbeterde strategieën geven voor alle {0} registraties van augustus dezelfde voorspellingen. De verplichte volgorde van structuur en garen verandert in {1} gevallen de voorspelling van de greedystrategie. Een nieuwe fout ontstaat als de verbeterde strategie ernaast zit en de referentie juist voorspelt.',
      'Các quy tắc đã cải thiện cho dự đoán giống nhau trên cả {0} hồ sơ tháng 8. Yêu cầu xem cấu trúc trước sợi làm thay đổi dự đoán tham lam trên {1} hồ sơ. Một ca mất dự đoán đúng xảy ra khi quy tắc mới sai còn đối chiếu đúng.'
    ],
    explain: [
      'Of the {0} repair errors, the new greedy alone got {1} right and the old greedy alone got {2} right. That adds {3} harms. The gap between the bound and the actual count grew from {4} to {5}, accounting for the other {6}. The actual count alone crosses the {7}-case limit.',
      'Sur les {0} erreurs de la stratégie améliorée, seule la nouvelle stratégie gloutonne a raison dans {1} cas et seule l’ancienne dans {2} cas. Cela ajoute {3} régressions. L’écart entre la borne et le décompte observé passe de {4} à {5}, ce qui explique les {6} cas restants. Le décompte lui-même dépasse la limite de {7} cas.',
      'De verbeterde strategie maakte {0} fouten. In {1} van die gevallen had alleen de nieuwe greedystrategie het goed, in {2} gevallen alleen de oude. Daardoor komen er {3} nieuwe fouten bij. De afstand tussen de bovengrens en het werkelijke aantal stijgt van {4} naar {5}. Dit verklaart de overige {6} gevallen. Het werkelijke aantal overschrijdt de limiet van {7} gevallen al.',
      'Trong {0} lỗi của quy tắc đã cải thiện, có {1} ca chỉ quy tắc tham lam mới đúng và {2} ca chỉ quy tắc cũ đúng. Số ca mất vì vậy tăng {3}. Khoảng cách từ cận đến số thực tế tăng từ {4} lên {5}, giải thích {6} ca còn lại. Số mất thực tế đã vượt ngưỡng {7} ca.'
    ],
    cross: [
      'Keeping the old reference and the same reviewed records fixes the harm bound at {0}. The repair opens an extra panel on {1} records, raising the upper loss gap from {2} to {3}. This isolates cost. The original greedy tree opens yarn first, so it cannot run unchanged under the new rule.',
      'À référence et dossiers examinés constants, la borne des régressions reste à {0}. La stratégie améliorée ouvre un dossier de plus dans {1} cas. La borne de l’écart de perte passe de {2} à {3} sous le seul effet du coût. L’ancien arbre glouton ouvre le fil en premier et doit donc être adapté à la nouvelle règle.',
      'Bij dezelfde oude referentie en dezelfde onderzochte registraties blijft de bovengrens van het aantal nieuwe fouten {0}. De verbeterde strategie opent in {1} gevallen een extra dossier. Alleen daardoor stijgt de bovengrens van het verliesverschil van {2} naar {3}. De oude beslisboom opent eerst het garendossier en moet dus worden aangepast aan de nieuwe regel.',
      'Giữ nguyên đối chiếu cũ và mẫu kiểm toán thì cận số ca mất vẫn là {0}. Quy tắc đã cải thiện mở thêm một hồ sơ cho {1} trường hợp, khiến cận trên chênh lệch tổn thất tăng từ {2} lên {3}. Đây là ảnh hưởng riêng của chi phí. Cây tham lam cũ mở hồ sơ sợi trước nên không thể dùng nguyên trạng theo quy định mới.'
    ],
    setup: [
      'Hold the repair fixed, require construction before yarn and cap spending at {0}. Review 25% of disagreements. A pair needs a negative upper loss gap and at most {1} harms at the upper bound.',
      'Fixez la stratégie améliorée, imposez la structure avant le fil et limitez le coût à {0}. Examinez 25 % des désaccords. Il faut une borne négative pour l’écart de perte et une borne des régressions au plus égale à {1}.',
      'Houd de verbeterde strategie vast, vereis eerst de structuur en dan het garen, en beperk de kosten tot {0}. Onderzoek 25% van de gevallen waarin de voorspellingen verschillen. Per paar moet de bovengrens van het verliesverschil negatief zijn en mag de bovengrens van het aantal nieuwe fouten niet hoger zijn dan {1}.',
      'Giữ quy tắc đã cải thiện cố định, yêu cầu xem cấu trúc trước sợi và giới hạn chi phí ở {0}. Xét 25% số ca bất đồng. Để đạt, cận trên chênh lệch tổn thất phải âm và cận số ca mất không vượt {1}.'
    ],
    separate: [
      'With a separate 5% allowance for each pair, the full posterior replay narrowly clears the loss test at {0}. Recomputed greedy exceeds the {1}-case harm limit.',
      'Avec 5 % pour chaque paire, la stratégie utilisant la loi a posteriori complète passe de justesse le test de perte à {0}. La stratégie gloutonne recalculée dépasse la limite de {1} régressions.',
      'Bij een afzonderlijke foutkans van 5% per paar slaagt de simulatie met volledige posterior met {0} net voor de verliestoets. De herberekende greedystrategie overschrijdt de limiet van {1} nieuwe fouten.',
      'Với 5% cho từng cặp, phương án dùng toàn bộ hậu nghiệm vừa đủ đạt kiểm định về tổn thất ở mức {0}. Quy tắc tham lam tính lại vượt ngưỡng mất {1} ca.'
    ],
    shared: [
      'Sharing 5% across the three pairs raises the full posterior upper gap to {0}. Only the cached replay clears both checks. The repair fails if all three references must be protected.',
      'La répartition des 5 % entre les trois paires porte la borne de l’écart avec la loi a posteriori complète à {0}. Seule la simulation avec mémorisation satisfait les deux critères. La stratégie améliorée échoue si les trois références doivent être protégées.',
      'Verdelen we de foutkans van 5% over de drie paren, dan stijgt de bovengrens van het verliesverschil voor de volledige posterior naar {0}. Alleen de simulatie met tijdelijke opslag voldoet aan beide eisen. De verbeterde strategie valt af als alle drie de referenties beschermd moeten worden.',
      'Chia 5% cho ba cặp khiến cận trên chênh lệch của phương án dùng toàn bộ hậu nghiệm tăng lên {0}. Chỉ phương án lưu tạm đạt cả hai điều kiện. Quy tắc đã cải thiện không đạt nếu phải bảo vệ cả ba đối chiếu.'
    ],
    full: [
      'Full information includes all four predictions. The recorded GSM stays hidden. A deterministic policy has a July floor of {0}.',
      'L’information complète donne les quatre prédictions. Le grammage réel reste masqué. En juillet, le minimum pour une stratégie déterministe est de {0}.',
      'Bij volledige informatie zijn alle vier de voorspellingen bekend. De geregistreerde oppervlaktemassa blijft verborgen. Voor een deterministische strategie is de laagst haalbare waarde in juli {0}.',
      'Đủ thông tin nghĩa là có cả bốn dự đoán. Định lượng ghi nhận vẫn bị ẩn. Với quy tắc tất định, mức thấp nhất tháng 7 là {0}.'
    ],
    reduced: [
      'Only the candidate faces the lower cap. Each prediction costs {0}. All three reference policies keep their original budgets.',
      'Seule la stratégie candidate subit la baisse du plafond. Chaque prédiction coûte {0}. Les trois références conservent leurs budgets initiaux.',
      'Alleen voor de kandidaat geldt het lagere budget. Elke voorspelling kost {0}. Alle drie de referentiestrategieën behouden hun oorspronkelijke budget.',
      'Hạn mức thấp hơn chỉ áp dụng cho quy tắc mới. Mỗi dự đoán tốn {0}. Cả ba quy tắc đối chiếu giữ ngân sách ban đầu.'
    ],
    limits: [
      'The exact hypergeometric bounds allocate {0} to each tail. Joint coverage is at least {1} for each fixed design separately, conditional on this batch. The upper loss gap combines both bounds and the observed spending difference.',
      'Les bornes hypergéométriques exactes attribuent {0} à chaque queue. Conditionnellement à ce lot, la couverture conjointe atteint au moins {1} pour chaque plan fixé séparément. La borne de l’écart de perte combine les deux bornes et la différence de coût observée.',
      'De exacte hypergeometrische grenzen wijzen aan elke staart een foutkans van {0} toe. Voor deze vaste groep en voor elk vooraf vastgelegd plan afzonderlijk is de gezamenlijke dekkingskans ten minste {1}. De bovengrens van het verliesverschil combineert beide grenzen met het waargenomen kostenverschil.',
      'Cận siêu bội chính xác phân bổ {0} cho mỗi đuôi. Trên lô cố định này, mỗi thiết kế được ấn định trước có độ bao phủ đồng thời ít nhất {1}. Cận trên chênh lệch tổn thất kết hợp hai cận và chênh lệch chi phí quan sát.'
    ],
    cost: [
      'The score adds the expected classification error to {0} times expected additional spend. Each new panel costs {1} budget units, adding {2} to the score. Previous spending is excluded.',
      'Le score additionne l’erreur de classification espérée et {0} fois le coût supplémentaire attendu. Chaque nouveau dossier coûte {1} unité de budget et ajoute {2} au score. Les coûts déjà engagés sont exclus.',
      'De score is de verwachte kans op een classificatiefout plus {0} maal de verwachte extra kosten. Elk nieuw dossier kost {1} budgeteenheden en verhoogt de score met {2}. Eerdere uitgaven tellen niet mee.',
      'Điểm bằng sai số phân loại kỳ vọng cộng {0} lần chi phí tăng thêm kỳ vọng. Mỗi hồ sơ mới tốn {1} đơn vị ngân sách, làm điểm tăng {2}. Không tính chi phí đã chi.'
    ]
  };
  const supported = ['en', 'fr', 'nl', 'vi'];
  const selector = document.getElementById('language');
  const requested = new URLSearchParams(location.search).get('lang');
  let language = supported.includes(requested) ? requested : 'en';
  const t = (key, ...args) => {
    const index = supported.indexOf(language);
    const template = narrative[key]?.[index] ?? copy[key]?.[index - 1] ?? (key === 'Pass turn' ? 'Pass' : key);
    return template.replace(/\{(\d+)\}/g, (_, i) => args[i]);
  };
  const normalize = s => s.trim().replace(/\s+/gu, ' ');
  const entries = [];
  const walker = document.createTreeWalker(document.documentElement, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    const source = node.nodeValue;
    const key = normalize(source);
    if (!Object.hasOwn(copy, key)) continue;
    entries.push(() => {
      node.nodeValue = language === 'en' ? source :
        source.replace(source.trim(), t(key));
    });
  }
  for (const elem of document.querySelectorAll('[aria-label]')) {
    const key = elem.getAttribute('aria-label');
    entries.push(() => elem.setAttribute('aria-label', t(key)));
  }
  const returns = Array.from(document.querySelectorAll('a[href^="index.html"]'));
  const render = () => {
    selector.value = language;
    document.documentElement.lang = language;
    entries.forEach(update => update());
    for (const anchor of returns) anchor.setAttribute('href', 'index.html?lang=' + language + anchor.hash);
  };
  render();
  selector.addEventListener('change', () => {
    if (!supported.includes(selector.value)) return;
    language = selector.value;
    const url = new URL(location.href);
    url.searchParams.set('lang', language);
    try { history.replaceState(null, '', url.href); } catch { /* Local file URLs can be immutable. */ }
    render();
    window.dispatchEvent(new Event('tex:language'));
  });
  return {t, get language() { return language; }};
})();
