'use strict';

// The HTML supplies the English source. Translate only existing static text nodes.
window.TexI18n = (() => {
  const copy = {
    "Testable Experiments & Knowledge · Policy replay": ["Testable Experiments & Knowledge · Mô phỏng quy tắc", "Testable Experiments & Knowledge · Simulation de la stratégie", "Testable Experiments & Knowledge · 策略回放"],
    "← Knitting lab": ["← Phòng thí nghiệm dệt kim", "← Laboratoire de tricotage", "← 针织实验室"],
    "Which panel should the team open?": ["Nhóm nên mở hồ sơ nào?", "Quel dossier l’équipe doit-elle ouvrir ?", "团队应打开哪份档案？"],
    "Testable experiments let two agents try different ways to infer fabric weight in grams per square metre (GSM). The knowledge graph specifies who can consult each record and when. Trace the policy,": ["Hai tác nhân có thể thử nhiều cách suy ra định lượng vải theo gam trên mét vuông (GSM). Đồ thị tri thức quy định ai được xem từng hồ sơ và vào lúc nào. Anh chị có thể theo dõi từng bước,", "Deux agents peuvent tester plusieurs méthodes pour estimer le grammage du tissu en grammes par mètre carré (GSM). Le graphe de connaissances définit qui peut consulter chaque dossier et à quel moment. Suivez la stratégie,", "两个智能体可以尝试不同方法，推断织物每平方米的克重（GSM）。知识图谱规定每份档案的查阅权限和顺序。可以逐步查看策略，"],
    "review the August results": ["xem kết quả tháng 8", "examinez les résultats d’août", "查看8月结果"],
    "or": ["hoặc", "ou", "或"],
    "compare reference policies": ["so sánh các quy tắc đối chiếu", "comparez les stratégies de référence", "比较参考策略"],
    ".": [".", ".", "。"],
    "See the transfer results": ["Xem kết quả trên dữ liệu mới", "Consultez les résultats sur de nouvelles données", "查看迁移结果"],
    "Enable JavaScript to explore the trained policy.": ["Bật JavaScript để khám phá quy tắc đã học.", "Activez JavaScript pour explorer la stratégie apprise.", "请启用 JavaScript 以查看已训练的策略。"],
    "Trained team": ["Nhóm đã huấn luyện", "Équipe entraînée", "已训练团队"],
    "One-step repair": ["Cải thiện một bước", "Amélioration en une étape", "单步改进"],
    "Require construction before yarn": ["Phải xem cấu trúc vải trước hồ sơ sợi", "Consulter la structure avant le fil", "查看纱线前须先查看织物结构"],
    "View ontology ↓": ["Xem bản thể học ↓", "Voir l’ontologie ↓", "查看本体 ↓"],
    "Trace the policy": ["Theo dõi từng bước", "Suivre les décisions", "逐步查看策略"],
    "← Back": ["← Quay lại", "← Retour", "← 返回"],
    "Reset": ["Làm lại", "Réinitialiser", "重置"],
    "What would another choice cost?": ["Lựa chọn khác có tổn thất bao nhiêu?", "Quel serait le coût d’un autre choix ?", "其他选择的损失是多少？"],
    "Compare each allowed action, then follow the selected policy. Lower expected loss is better.": ["So sánh từng hành động được phép rồi làm theo quy tắc đã chọn. Tổn thất kỳ vọng càng thấp càng tốt.", "Comparez les actions autorisées, puis suivez la stratégie sélectionnée. Une perte espérée plus faible est préférable.", "比较各项允许的操作，然后按所选策略继续。期望损失越低越好。"],
    "How the scores work": ["Cách tính điểm", "Comment lire les scores", "评分方法"],
    "The team resolves proposals in priority order. A negative margin means a feasible alternative has lower expected loss. These are July model comparisons, separate from the observed August results.": ["Nhóm xét đề xuất theo thứ tự ưu tiên. Chênh lệch âm nghĩa là có phương án khả thi với tổn thất kỳ vọng thấp hơn. So sánh này dùng mô hình tháng 7. Kết quả tháng 8 được đánh giá riêng.", "L’équipe arbitre les propositions selon l’ordre de priorité. Une marge négative indique qu’une autre action autorisée réduit la perte espérée. Le calcul utilise le modèle de juillet. Les résultats d’août sont évalués séparément.", "团队按优先顺序处理提议。差值为负表示存在期望损失更低的可行方案。此处比较基于7月模型，8月实测结果另行评估。"],
    "Current GSM probabilities": ["Xác suất hiện tại theo nhóm định lượng", "Probabilités par classe de grammage", "当前克重类别概率"],
    "Ontology": ["Bản thể học", "Ontologie", "本体"],
    "/ Knitting": ["/ Dệt kim", "/ Tricotage", "/ 针织"],
    "What can each agent observe?": ["Mỗi tác nhân được quan sát những gì?", "Que peut observer chaque agent ?", "每个智能体可以观察什么？"],
    "JSON-LD source ↗︎": ["Nguồn JSON-LD ↗", "Source JSON-LD ↗", "JSON-LD 源文件 ↗"],
    "A classifier reads each panel’s fields and reveals one predicted GSM band. The recorded GSM stays hidden until evaluation.": ["Bộ phân loại đọc các trường của mỗi hồ sơ và chỉ trả về một nhóm định lượng dự đoán. Định lượng ghi nhận được giữ kín đến khi đánh giá.", "Un classifieur lit les champs de chaque dossier et indique une classe de grammage prédite. Le grammage enregistré reste masqué jusqu’à l’évaluation.", "分类器读取每份档案中的字段，仅返回一个预测克重类别。记录中的实际克重在评估前保持隐藏。"],
    "Owner": ["Phụ trách", "Responsable", "负责人"],
    "Panel": ["Hồ sơ", "Dossier", "档案"],
    "Textile concept": ["Khái niệm dệt may", "Concept textile", "纺织概念"],
    "Input fields": ["Trường đầu vào", "Champs d’entrée", "输入字段"],
    "Access or prediction": ["Quyền xem hoặc dự đoán", "Accès ou prédiction", "访问权限或预测"],
    "HCLM / Human review": ["HCLM / Con người xét duyệt", "HCLM / Examen humain", "HCLM / 人工审核"],
    "Would you approve the team policy?": ["Anh chị có phê duyệt quy tắc của nhóm?", "Approuveriez-vous la stratégie de l’équipe ?", "是否批准团队策略？"],
    "Retrospective demo": ["Minh họa hồi cứu", "Démonstration rétrospective", "回顾性演示"],
    "The audit compares the selected policy with greedy acquisition on": ["Kiểm toán so sánh quy tắc đã chọn với quy tắc tham lam trên", "L’audit compare la stratégie choisie à la stratégie gloutonne sur", "本次审核比较所选策略与贪心策略，共采用"],
    "August records.": ["hồ sơ tháng 8.", "dossiers du mois d’août.", "条8月记录。"],
    "Exploring a single path leaves this audit unchanged.": ["Việc xem riêng một lộ trình không làm thay đổi kết quả kiểm toán này.", "L’exploration d’un parcours ne modifie pas cet audit.", "探索单条路径不影响审核结果。"],
    "Recorded August performance": ["Kết quả thực tế tháng 8", "Résultats observés en août", "8月实测表现"],
    "Policy": ["Quy tắc", "Stratégie", "策略"],
    "Errors": ["Số lỗi", "Erreurs", "错误数"],
    "Mean spend": ["Chi phí TB", "Coût moyen", "平均开销"],
    "Loss J": ["Tổn thất J", "Perte J", "损失 J"],
    "Fixed audit plan · share of disagreements": ["Kế hoạch kiểm toán cố định · tỷ lệ bất đồng được xét", "Plan d’audit fixe · part des désaccords examinés", "固定审核计划 · 抽查分歧比例"],
    "Sampling and uncertainty": ["Lấy mẫu và độ bất định", "Échantillonnage et incertitude", "抽样与不确定性"],
    "Each plan samples conflicting predictions without replacement. A harm occurs when only the selected policy is wrong. A benefit occurs when only greedy is wrong. If both are wrong the difference in error is zero.": ["Mỗi kế hoạch lấy mẫu không hoàn lại từ các dự đoán bất đồng. Một ca mất dự đoán đúng xảy ra khi chỉ quy tắc đã chọn sai. Một ca sửa đúng xảy ra khi chỉ quy tắc tham lam sai. Nếu cả hai đều sai, chênh lệch lỗi bằng không.", "Chaque plan prélève sans remise des cas de désaccord. Il y a régression si seule la stratégie choisie se trompe et correction si seule la stratégie gloutonne se trompe. Si les deux se trompent, la différence d’erreur est nulle.", "从预测不一致的案例中进行不放回抽样。仅所选策略出错时记为新增错误，仅贪心策略出错时记为纠正。两者都错时，错误差为零。"],
    "Choose the audit size before reviewing labels. These examples do not permit extending a sample until it passes or selecting the most favourable result.": ["Chọn cỡ mẫu trước khi xem nhãn. Không tiếp tục lấy mẫu cho đến khi đạt hoặc chọn kết quả thuận lợi nhất sau khi xem nhãn.", "Fixez la taille de l’échantillon avant de consulter les étiquettes. Il est exclu d’agrandir l’échantillon jusqu’à la réussite ou de retenir le résultat le plus favorable.", "须在查看标签前确定样本量。不得反复扩大样本直至通过，也不得事后挑选最有利的结果。"],
    "Approve in demo": ["Phê duyệt thử", "Approuver dans la démo", "模拟批准"],
    "Hold": ["Tạm hoãn", "Différer", "暂缓"],
    "Clear decision": ["Xóa quyết định", "Effacer la décision", "清除决定"],
    "Decisions stay on this page. No approval is sent or recorded in a factory system.": ["Quyết định chỉ có hiệu lực trên trang này. Không có phê duyệt nào được gửi hoặc lưu trong hệ thống nhà máy.", "Les décisions restent sur cette page. Aucune approbation n’est transmise ou enregistrée dans le système d’une usine.", "决定仅保留在本页，不会向工厂系统发送或记录批准结果。"],
    "Reference sensitivity / Retrospective analysis": ["Độ nhạy với quy tắc đối chiếu / Phân tích hồi cứu", "Sensibilité à la référence / Analyse rétrospective", "参考策略敏感性 / 回顾性分析"],
    "Why does the bound change when predictions stay the same?": ["Vì sao cận thay đổi khi dự đoán giữ nguyên?", "Pourquoi la borne change-t-elle à prédictions constantes ?", "预测不变时，为何上界会变化？"],
    "Previously correct predictions lost": ["Số dự đoán đúng trước đây bị mất", "Prédictions correctes perdues", "原本正确但改后出错的数量"],
    "Each audit uses 25% of disagreements and a 5% error allowance.": ["Mỗi kiểm toán xét 25% số ca bất đồng với mức sai số cho phép 5%.", "Chaque audit porte sur 25 % des désaccords avec un risque d’erreur de 5 %.", "每次审核抽查25%的分歧，允许的错误概率为5%。"],
    "Full count": ["Số thực tế", "Nombre observé", "实际数量"],
    "Distance to upper bound": ["Khoảng cách tới cận trên", "Écart à la borne supérieure", "与上界的差距"],
    "Same access rule, three possible reference policies": ["Cùng quy tắc truy cập, ba phương án đối chiếu", "Une règle d’accès, trois stratégies de référence", "同一访问规则下的三种参考策略"],
    "Statistical error allowance": ["Mức sai số thống kê cho phép", "Risque d’erreur statistique", "统计错误概率"],
    "5% per pair": ["5% cho mỗi cặp", "5 % par paire", "每对5%"],
    "5% across all three": ["5% cho cả ba cặp", "5 % pour les trois paires", "三对合计5%"],
    "Reference policy": ["Quy tắc đối chiếu", "Stratégie de référence", "参考策略"],
    "Reviewed": ["Đã xét", "Cas examinés", "已审核"],
    "Actual harms": ["Số mất thực tế", "Régressions observées", "实际新增错误"],
    "Harm bound": ["Cận số mất", "Borne des régressions", "新增错误上界"],
    "Upper loss gap": ["Cận trên chênh lệch tổn thất", "Borne de l’écart de perte", "损失差上界"],
    "Result": ["Kết quả", "Résultat", "结果"],
    "What changes in each comparison?": ["Mỗi so sánh thay đổi điều gì?", "Que change chaque comparaison ?", "每项比较改变了什么？"],
    "Under the hypothetical rule the team must open construction before yarn. Recomputed greedy follows the new action menu and opens stitch first. The cached replay opens construction before yarn and supplies its result only when the old greedy tree asks for it. It requires permission to defer use of the stored result. The full posterior replay buys exactly the same panels as the cached replay and uses every observed message to classify.": ["Theo quy tắc giả định, phải xem cấu trúc vải trước hồ sơ sợi. Quy tắc tham lam tính lại theo các lựa chọn mới sẽ mở hồ sơ vòng sợi đầu tiên. Phương án lưu tạm mở cấu trúc trước sợi nhưng chỉ cung cấp kết quả khi quy tắc cũ yêu cầu. Cách này cần được phép hoãn dùng kết quả. Phương án dùng toàn bộ hậu nghiệm mở cùng các hồ sơ và sử dụng mọi tín hiệu quan sát được để phân loại.", "La règle expérimentale impose d’ouvrir la structure avant le fil. La stratégie gloutonne recalculée choisit d’abord les réglages de maille. La simulation avec mémorisation ouvre la structure avant le fil, mais ne transmet le résultat que si l’ancien arbre le demande. Elle suppose que l’usage d’une information peut être différé. La simulation avec loi a posteriori complète ouvre les mêmes dossiers et utilise toutes les observations pour classer le tissu.", "假设要求先看织物结构，再看纱线。重新计算的贪心策略首先查看线圈设置。缓存回放先打开结构档案，但仅在旧策略请求时提供相应结果，因此需获准延迟使用。完整后验回放获取相同的档案，并利用所有已观测信息进行分类。"],
    "For each comparison the audit samples one quarter of disagreements without replacement, rounded up. The full counts use all August labels for a retrospective check. Only sampled labels enter the bounds. A pair meets the checks when the upper loss gap is negative and the harm bound is within the limit. The shared plan divides 5% equally across three comparisons and then equally between each pair’s two tails.": ["Mỗi cặp lấy mẫu không hoàn lại một phần tư số ca bất đồng, làm tròn lên. Toàn bộ nhãn tháng 8 dùng để đối chiếu hồi cứu. Chỉ nhãn trong mẫu được dùng để tính cận. Cặp đạt khi cận trên chênh lệch tổn thất âm và cận số mất không vượt ngưỡng. Kế hoạch chung chia đều 5% cho ba cặp, rồi chia đều cho hai đuôi của mỗi cặp.", "Pour chaque paire, on prélève sans remise un quart des désaccords, arrondi à l’entier supérieur. Le bilan rétrospectif utilise toutes les étiquettes d’août. Seul l’échantillon sert au calcul des bornes. Il faut une borne supérieure négative pour l’écart de perte et une borne des régressions sous le seuil ou égale à celui-ci. Le plan commun répartit 5 % à parts égales entre les trois paires, puis entre les deux queues de chaque paire.", "每对策略从分歧中不放回抽取四分之一，向上取整。全部8月标签用于回顾性核对，仅用样本标签计算上界。损失差上界为负且新增错误上界不超过限额时才通过。共享方案将5%均分给三对策略，再在每对的两个尾部均分。"],
    "Before a prospective audit, specify the policy being replaced, the sample size and the error allowance. Choosing a favourable comparison after seeing the labels invalidates that decision procedure. This analysis leaves the review above unchanged.": ["Trước kiểm toán, cần ấn định quy tắc bị thay thế, cỡ mẫu và mức sai số. Chọn cách đối chiếu có lợi sau khi xem nhãn sẽ làm mất hiệu lực của quy trình. Phân tích này không thay đổi phần xét duyệt phía trên.", "Avant l’audit, fixez la stratégie à remplacer, la taille de l’échantillon et le risque d’erreur. Choisir la référence la plus favorable après avoir vu les étiquettes invalide la procédure. Cette analyse ne modifie pas l’examen ci-dessus.", "审核前应确定被替换的策略、样本量和允许的错误概率。查看标签后再选择有利的对照会使程序失效。本分析不改变上方审核。"],
    "Knitting data / Feasibility": ["Dữ liệu dệt kim / Tính khả thi", "Données de tricotage / Faisabilité", "针织数据 / 可行性"],
    "Can any policy keep harm at or below 2% for all three references?": ["Có quy tắc nào giữ tỷ lệ mất dự đoán đúng ở mức 2% trở xuống cho cả ba đối chiếu?", "Peut-on limiter les régressions à 2 % pour chacune des trois références ?", "是否有策略能对全部三个参考策略将新增错误率控制在2%以内？"],
    "Each value is the smallest possible maximum expected harm rate across the": ["Mỗi giá trị là mức mất dự đoán đúng kỳ vọng thấp nhất có thể bảo đảm trong trường hợp xấu nhất khi xét", "Chaque valeur minimise le taux maximal de régression attendu pour les", "每个值是针对"],
    "three fixed references": ["ba quy tắc đối chiếu cố định", "trois références fixes", "三个固定参考策略"],
    ". A harm occurs when a reference gets the GSM band right and the candidate gets it wrong. We optimise a new randomised policy for each scenario, requiring construction before yarn.": [". Một ca mất xảy ra khi đối chiếu dự đoán đúng nhóm định lượng còn quy tắc mới sai. Mỗi kịch bản tối ưu một quy tắc ngẫu nhiên riêng, yêu cầu xem cấu trúc trước sợi.", ". Il y a régression si la référence prédit la bonne classe et que la stratégie candidate se trompe. Pour chaque scénario, on optimise une stratégie aléatoire sous la contrainte de consulter la structure avant le fil.", "可达的最小最坏期望新增错误率。若参考策略判对克重类别而新策略判错，即计为新增错误。在各场景下分别优化随机策略，均须先看结构再看纱线。"],
    "Known joint distribution": ["Phân phối đồng thời đã biết", "Loi jointe connue", "已知联合分布"],
    "Candidate cap": ["Hạn mức của quy tắc mới", "Budget de la stratégie candidate", "候选策略预算上限"],
    "July fit": ["Khớp tháng 7", "Ajustement de juillet", "7月拟合"],
    "August": ["Tháng 8", "Août", "8月"],
    "August · new lots": ["Tháng 8 · lô mới", "Août · nouveaux lots", "8月 · 新批次"],
    "Unknown dependence · full budget": ["Phụ thuộc chưa biết · đủ ngân sách", "Dépendance inconnue · budget complet", "未知依赖关系 · 全额预算"],
    "Marginal probabilities": ["Xác suất biên", "Probabilités marginales", "边缘概率"],
    "July joint fit": ["Khớp đồng thời tháng 7", "Loi jointe de juillet", "7月联合拟合"],
    "Marginals only": ["Chỉ dùng biên", "Marginales seules", "仅边缘概率"],
    "Keep July’s GSM band frequencies fixed. Each panel’s predictions within each band follow the fitted probabilities or vary within the selected range. The panels can depend on one another in any way.": ["Giữ cố định tần suất nhóm định lượng của tháng 7. Trong mỗi nhóm, dự đoán của từng hồ sơ tuân theo xác suất đã khớp hoặc dao động trong khoảng đã chọn. Các hồ sơ có thể phụ thuộc tùy ý.", "Les fréquences des classes de juillet restent fixes. Dans chaque classe, les prédictions de chaque dossier suivent les probabilités ajustées ou varient dans la plage choisie. La dépendance entre dossiers est libre.", "固定7月各克重类别的频率。给定类别时，各档案的预测服从拟合概率，或在所选范围内变化。档案之间可任意依赖。"],
    "August values use the recorded labels to optimise separately on the whole batch and on new lots. These retrospective limits cannot establish future safety. Even at or below 2%, a candidate still needs a loss comparison and an independent review.": ["Các mức tháng 8 dùng nhãn thực tế để tối ưu riêng cho toàn bộ hồ sơ và nhóm lô mới. Các cận hồi cứu không bảo đảm an toàn trong tương lai. Dù đạt 2% trở xuống vẫn phải so sánh tổn thất và xét duyệt độc lập.", "Les valeurs d’août utilisent les étiquettes connues pour optimiser séparément sur le lot complet et les nouveaux lots. Ces limites rétrospectives ne garantissent pas la sécurité future. Même à 2 % ou moins, une comparaison des pertes et un examen indépendant restent nécessaires.", "利用已记录标签分别对8月全部记录和新批次优化。这些回顾性限值无法保证未来表现。即使达到2%或更低，也仍需比较损失并独立审核。"],
    "About the data and the two agents": ["Dữ liệu và hai tác nhân", "Les données et les deux agents", "数据与两个智能体"],
    "Panel classifiers use June records. The planning model uses July records. August records are held out for evaluation. The planning model combines 99% of the July empirical distribution with 1% uniform mass. Each panel reveals one model prediction among three bands, so your path can include combinations absent from July. The chosen symbols are examples, not observations from an individual order.": ["Bộ phân loại được huấn luyện bằng hồ sơ tháng 6, mô hình lập kế hoạch dùng tháng 7 và tháng 8 dành để đánh giá. Mô hình kết hợp 99% phân phối thực nghiệm tháng 7 với 1% phân phối đều. Mỗi hồ sơ chỉ cho biết dự đoán một trong ba nhóm. Có thể gặp tổ hợp không xuất hiện trong tháng 7. Các lựa chọn chỉ là ví dụ, không gắn với một đơn hàng cụ thể.", "Les classifieurs utilisent les données de juin, le modèle de planification celles de juillet et l’évaluation celles d’août. Le modèle combine 99 % de la distribution empirique de juillet et 1 % de masse uniforme. Chaque dossier fournit une prédiction parmi trois classes. Certaines combinaisons peuvent être absentes des données de juillet. Les choix illustrent des parcours possibles et ne décrivent aucune commande individuelle.", "分类器使用6月记录，规划模型使用7月记录，8月记录仅用于评估。规划模型将99%的7月经验分布与1%的均匀分布混合。每份档案给出三个类别之一，路径可能包含7月未出现的组合。所选类别仅为示例，并非某一订单的观测值。"],
    "Agent A covers machine brand and geometry plus fabric construction. Agent B covers yarn count and composition plus stitch settings. Both use the shared history of revealed symbols. Each agent may nominate a panel or pass. When both nominate a panel, the agent with priority wins. Priority alternates after each purchase. Once opened, a panel cannot be bought again.": ["Tác nhân A phụ trách nhãn hiệu, hình học máy và cấu trúc vải. B phụ trách chi số, thành phần sợi và thiết lập vòng sợi. Hai bên chia sẻ lịch sử các kết quả. Mỗi bên có thể đề xuất hồ sơ hoặc bỏ lượt. Nếu cùng đề xuất, bên có quyền ưu tiên được chọn. Quyền này luân phiên sau mỗi lần mở. Mỗi hồ sơ chỉ mở một lần.", "L’agent A gère la marque et la géométrie de la machine ainsi que la structure du tissu. L’agent B gère le titre et la composition du fil ainsi que les réglages de maille. Ils partagent l’historique des résultats. Chacun peut proposer un dossier ou passer. En cas de conflit, l’agent prioritaire l’emporte. La priorité alterne après chaque ouverture. Chaque dossier ne peut être ouvert qu’une seule fois.", "智能体A负责机器品牌、几何参数与织物结构，B负责纱线细度、成分与线圈设置。双方共享已揭示结果。每方可以提议或放弃。双方均提议时优先方获选。每次打开后优先权交替。每份档案仅可打开一次。"],
    "The trained team uses cooperative multi-agent reinforcement learning (MARL). The repair makes a single policy-improvement sweep using the trained team’s continuation values. One agent nominates the resulting panel and the other passes, or both pass to stop. After that change we recompute every comparison with the repaired continuation. Further improvements may still be possible.": ["Nhóm dùng học tăng cường đa tác nhân hợp tác (MARL). Bước cải thiện duy nhất dựa vào giá trị tiếp diễn của nhóm đã huấn luyện. Một bên đề xuất hồ sơ, bên kia bỏ lượt, hoặc cả hai cùng dừng. Sau đó mọi so sánh đều được tính lại với quy tắc mới. Vẫn có thể cải thiện thêm.", "L’équipe utilise l’apprentissage par renforcement multi-agent coopératif (MARL). L’amélioration effectue une seule mise à jour à partir des valeurs de continuation de l’équipe entraînée. Un agent propose le dossier et l’autre passe, ou les deux passent pour s’arrêter. Les comparaisons sont ensuite recalculées avec la stratégie révisée. D’autres améliorations restent possibles.", "团队采用合作式多智能体强化学习（MARL）。改进步骤根据训练好的团队后续价值进行一次策略更新。一个智能体提议而另一个放弃，或两者均放弃以停止。随后按新策略重新计算全部比较。仍有进一步改进的可能。"],
    "The goal is to recover a recorded fabric specification. Panel costs are experimental budget units. Output bands use thresholds of 140 and 200 g/m². The audit applies only to the recorded August batch.": ["Mục tiêu là khôi phục thông số vải đã ghi nhận. Chi phí tính theo đơn vị ngân sách thử nghiệm. Ngưỡng phân nhóm là 140 và 200 g/m². Kiểm toán chỉ áp dụng cho dữ liệu tháng 8 đã ghi nhận.", "Le but est de retrouver une spécification textile enregistrée. Les coûts sont exprimés en unités de budget expérimentales. Les seuils de grammage sont de 140 et 200 g/m². L’audit porte uniquement sur les données enregistrées en août.", "目标是恢复已记录的织物规格。费用以实验预算单位计，克重分组阈值为140和200 g/m²。审核仅适用于已有的8月记录。"],
    "Source · T. Ahmed,": ["Nguồn · T. Ahmed,", "Source · T. Ahmed,", "来源 · T. Ahmed，"],
    "Knitting-dataset, version 1": ["Knitting-dataset, phiên bản 1", "Knitting-dataset, version 1", "Knitting-dataset，第1版"],
    "Knitting lab": ["Phòng thí nghiệm dệt kim", "Laboratoire de tricotage", "针织实验室"],
    "Policy and access rule": ["Quy tắc và quyền truy cập", "Stratégie et règle d’accès", "策略与访问规则"],
    "Panel outcomes": ["Kết quả từng hồ sơ", "Résultats des dossiers", "档案结果"],
    "Panel ownership, textile concepts, inputs and predicted values": ["Bên phụ trách, khái niệm dệt may, đầu vào và dự đoán", "Responsables, concepts textiles, entrées et valeurs prédites", "档案负责人、纺织概念、输入和预测值"],
    "Fixed repaired candidate compared with three reference policies requiring construction before yarn": ["So sánh quy tắc đã cải thiện cố định với ba quy tắc yêu cầu xem cấu trúc trước sợi", "Comparaison de la stratégie améliorée avec trois références imposant la structure avant le fil", "比较固定改进策略与三个要求先看结构再看纱线的参考策略"],
    "Language": ["Ngôn ngữ", "Langue", "语言"],
    "Machine": ["Máy dệt", "Machine", "机器"],
    "Construction": ["Cấu trúc", "Structure", "织物结构"],
    "Yarn & composition": ["Sợi và thành phần", "Fil et composition", "纱线与成分"],
    "Stitch": ["Vòng sợi", "Maille", "线圈"],
    "Knitting machine configuration": ["Cấu hình máy dệt kim", "Configuration de la machine à tricoter", "针织机配置"],
    "Fabric structure": ["Cấu trúc vải", "Structure du tissu", "织物组织"],
    "Yarn specification": ["Thông số sợi", "Caractéristiques du fil", "纱线规格"],
    "Stitch settings": ["Thiết lập vòng sợi", "Réglages de maille", "线圈设置"],
    "brand": ["hãng máy", "marque", "品牌"],
    "machine": ["thông số máy", "machine", "机器参数"],
    "construction": ["cấu trúc", "structure", "结构"],
    "yarn": ["chi số sợi", "titre du fil", "纱线细度"],
    "composition": ["thành phần", "composition", "成分"],
    "stitch": ["vòng sợi", "maille", "线圈"],
    "Stop": ["Dừng", "Arrêt", "停止"],
    "Repair": ["Đã cải thiện", "Amélioration", "改进策略"],
    "Greedy": ["Tham lam", "Gloutonne", "贪心策略"],
    "already open": ["đã mở", "déjà ouvert", "已打开"],
    "requires {0}": ["cần mở {0}", "ouvrir {0} d’abord", "须先查看{0}"],
    "and": ["và", "et", "和"],
    "over budget": ["vượt ngân sách", "budget dépassé", "超出预算"],
    "Blocked": ["Bị chặn", "Bloqué", "已阻止"],
    "Requested": ["Được yêu cầu", "Demandé", "已请求"],
    "Available": ["Có thể mở", "Disponible", "可用"],
    "Agent {0}": ["Tác nhân {0}", "Agent {0}", "智能体{0}"],
    "Concept": ["Khái niệm", "Concept", "概念"],
    "Inputs": ["Đầu vào", "Entrées", "输入"],
    "Controls {0}": ["Phụ trách {0}", "Gère {0}", "负责{0}"],
    "Priority": ["Ưu tiên", "Prioritaire", "优先"],
    "Second": ["Thứ hai", "En second", "次优先"],
    "Pass turn": ["Bỏ lượt", "Passe", "放弃"],
    "Proposes": ["Đề xuất", "Propose", "提议"],
    "Veto": ["Loại", "Exclu", "不可选"],
    "Chosen": ["Đã chọn", "Choisi", "已选"],
    "The alternative has lower expected loss.": ["Phương án khác có tổn thất kỳ vọng thấp hơn.", "L’autre option a une perte espérée plus faible.", "备选操作的期望损失更低。"],
    "The chosen action has lower expected loss.": ["Phương án đã chọn có tổn thất kỳ vọng thấp hơn.", "L’action choisie a une perte espérée plus faible.", "所选操作的期望损失更低。"],
    "The two choices tie.": ["Hai phương án ngang nhau.", "Les deux options sont à égalité.", "两个选项相同。"],
    "Best alternative − chosen": ["Phương án thay thế tốt nhất − phương án đã chọn", "Meilleure alternative − choix retenu", "最优备选操作 − 所选操作"],
    "versus": ["so với", "contre", "对比"],
    "Open {0}": ["Mở hồ sơ {0}", "Ouvrir le dossier {0}", "打开{0}档案"],
    "Predict {0} g/m²": ["Dự đoán {0} g/m²", "Prédiction {0} g/m²", "预测 {0} g/m²"],
    "Panel {0} · cost {1}": ["Hồ sơ {0} · chi phí {1}", "Dossier {0} · coût {1}", "档案 {0} · 费用 {1}"],
    "Choose the panel’s prediction": ["Chọn dự đoán của hồ sơ", "Choisissez la prédiction du dossier", "选择档案的预测结果"],
    "Pass": ["Đạt", "Réussi", "通过"],
    "Fail": ["Không đạt", "Échec", "未通过"],
    "{0} plan": ["Kế hoạch {0}", "Plan à {0}", "{0}抽查计划"],
    "Upper loss gap vs greedy": ["Cận trên chênh lệch tổn thất so với tham lam", "Borne de l’écart de perte avec la stratégie gloutonne", "相对贪心策略的损失差上界"],
    "Must be below zero": ["Phải âm", "Doit être négative", "必须小于零"],
    "Upper harm rate": ["Cận trên tỷ lệ mất", "Borne du taux de régression", "新增错误率上界"],
    "At most {0} of all August cases": ["Tối đa {0} tổng số ca tháng 8", "Au plus {0} des cas d’août", "至多占8月全部案例的{0}"],
    "Eligible for human review": ["Đủ điều kiện để con người xét duyệt", "Admissible à un examen humain", "符合人工审核条件"],
    "Blocked · keep the greedy policy": ["Không đạt · giữ quy tắc tham lam", "Refus · conserver la stratégie gloutonne", "未通过 · 保留贪心策略"],
    "A human reviewer must still decide.": ["Người xét duyệt vẫn phải đưa ra quyết định.", "La décision finale revient à la personne chargée de l’examen.", "最终仍须由审核人员决定。"],
    "Approval is unavailable because at least one check failed.": ["Không thể phê duyệt vì ít nhất một điều kiện không đạt.", "L’approbation est impossible car au moins un contrôle a échoué.", "至少一项检查未通过，无法批准。"],
    "Demo decision · Approved by reviewer.": ["Quyết định thử · Người duyệt đã phê duyệt.", "Simulation · Approbation accordée.", "模拟决定 · 人工审核已批准。"],
    "Demo decision · Held for further review.": ["Quyết định thử · Tạm hoãn để xem xét thêm.", "Simulation · Décision différée pour examen complémentaire.", "模拟决定 · 暂缓以待进一步审核。"],
    "Original greedy": ["Tham lam ban đầu", "Stratégie gloutonne initiale", "原贪心策略"],
    "Recomputed greedy": ["Tham lam tính lại", "Stratégie gloutonne recalculée", "重算贪心策略"],
    "Cached replay": ["Mở lại có lưu tạm", "Simulation avec mémorisation", "缓存回放"],
    "Full posterior replay": ["Dùng toàn bộ hậu nghiệm", "Loi a posteriori complète", "完整后验回放"],
    "Meets both": ["Đạt cả hai", "Deux critères satisfaits", "两项通过"],
    "Harm too high": ["Mất quá nhiều", "Trop de régressions", "新增错误过多"],
    "Gap ≥ 0": ["Chênh lệch ≥ 0", "Écart ≥ 0", "差值 ≥ 0"],
    "{0} of {1}": ["{0} trên {1}", "{0} sur {1}", "{0} / {1}"],
    "{0} actual · {1} bound": ["Thực tế {0} · cận {1}", "{0} observées · borne {1}", "实际 {0} · 上界 {1}"],
    "Limit · {0} cases": ["Ngưỡng · {0} ca", "Limite · {0} cas", "限额 · {0} 例"],
    "The {0}-case increase = {1} + {2}": ["Tăng {0} ca = {1} + {2}", "Hausse de {0} cas = {1} + {2}", "增加 {0} 例 = {1} + {2}"],
    "Why did the harm bound rise from {0} to {1}?": ["Vì sao cận số ca mất tăng từ {0} lên {1}?", "Pourquoi la borne des régressions passe-t-elle de {0} à {1} ?", "为何新增错误数上界从{0}升至{1}？"],
    "Exact": ["Chính xác", "Exactes", "精确值"],
    "panel": ["hồ sơ", "dossier", "份档案"],
    "panels": ["hồ sơ", "dossiers", "份档案"],
    "percentage point": ["điểm phần trăm", "point de pourcentage", "个百分点"],
    "percentage points": ["điểm phần trăm", "points de pourcentage", "个百分点"],
    "Only stopping is feasible. All four panels are open.": ["Chỉ có thể dừng. Cả bốn hồ sơ đều đã mở.", "Seul l’arrêt est possible. Les quatre dossiers sont ouverts.", "四份档案均已打开，只能停止。"],
    "{0} of {1} left": ["Còn {0} trên {1}", "Reste {0} sur {1}", "剩余 {0} / {1}"],
    "Both agents pass. The most probable band becomes the prediction.": ["Cả hai bỏ lượt. Chọn nhóm có xác suất cao nhất làm dự đoán.", "Les deux agents passent. La classe la plus probable est retenue.", "两个智能体均放弃，选取概率最高的类别作为预测。"],
    "Agent {0} passes. Agent {1} nominates the panel.": ["Tác nhân {0} bỏ lượt. Tác nhân {1} đề xuất hồ sơ.", "L’agent {0} passe. L’agent {1} propose le dossier.", "智能体{0}放弃。智能体{1}提议查看此档案。"],
    "Agent {0} nominates the panel. The other agent passes.": ["Tác nhân {0} đề xuất hồ sơ. Tác nhân còn lại bỏ lượt.", "L’agent {0} propose ce dossier. L’autre agent passe.", "智能体{0}提议查看此档案，另一方放弃。"],
    "Both agents nominate a panel. Agent {0} has priority.": ["Cả hai cùng đề xuất. Tác nhân {0} được ưu tiên.", "Les deux agents font une proposition. L’agent {0} a la priorité.", "两个智能体都提出了建议。智能体{0}优先。"],
    "Use Back to try another prediction or Reset to return to the start.": ["Chọn Quay lại để thử dự đoán khác hoặc Làm lại để về đầu.", "Choisissez Retour pour essayer une autre prédiction ou Réinitialiser pour recommencer.", "选择“返回”尝试其他预测，或选择“重置”重新开始。"],
    "Each symbol is a model prediction. Select one to reveal the next decision.": ["Mỗi ký hiệu là một dự đoán của mô hình. Chọn một để xem quyết định tiếp theo.", "Chaque symbole est une prédiction du modèle. Choisissez-en un pour voir la décision suivante.", "每个符号代表模型预测。选择一个以查看下一步。"],
    "No July records match this path. These probabilities come entirely from the uniform smoothing model.": ["Không có hồ sơ tháng 7 phù hợp với lộ trình này. Các xác suất hoàn toàn đến từ thành phần làm trơn đều.", "Aucun dossier de juillet ne correspond à ce parcours. Les probabilités proviennent uniquement du lissage uniforme.", "没有匹配此路径的7月记录。概率完全来自均匀平滑项。"],
    "All three policies use the base access rules.": ["Cả ba quy tắc dùng quyền truy cập ban đầu.", "Les trois stratégies suivent les règles d’accès initiales.", "三种策略均采用基本访问规则。"],
    "Base case. Any unopened panel is available. Try the hypothetical rule to compare policies.": ["Trường hợp cơ sở. Mọi hồ sơ chưa xem đều có thể mở. Hãy thử quy định giả định để so sánh.", "Cas de base. Tout dossier encore fermé est disponible. Essayez la règle expérimentale pour comparer les stratégies.", "基本情形下可打开任意未查看的档案。尝试假设规则以比较策略。"],
    "Hypothetical rule on. We recomputed all three policies on the same records. Changing the rule resets the path and review.": ["Đã bật quy định giả định. Cả ba quy tắc được tính lại trên cùng dữ liệu. Đổi quy định sẽ đặt lại lộ trình và quyết định xét duyệt.", "Règle expérimentale activée. Les trois stratégies sont recalculées sur les mêmes données. Un changement réinitialise le parcours et l’examen.", "假设规则已启用。三种策略已按相同记录重新计算。更改规则将重置路径和审核。"],
    "One coordinated update uses July loss estimates to revise the team’s proposals. Scores use the revised policy.": ["Bước cập nhật phối hợp dùng ước lượng tổn thất tháng 7 để sửa đề xuất của nhóm. Điểm được tính theo quy tắc đã sửa.", "Une mise à jour coordonnée révise les propositions à partir des pertes estimées en juillet. Les scores utilisent la stratégie révisée.", "协调更新根据7月损失估计修订团队提议。评分采用修订后的策略。"],
    "Each agent learns which panel to request or when to pass. Try the one-step repair to compare their joint decision.": ["Mỗi tác nhân học cách chọn hồ sơ hoặc bỏ lượt. Hãy thử cải thiện một bước để so sánh quyết định chung.", "Chaque agent apprend quel dossier demander ou quand passer. Essayez l’amélioration en une étape pour comparer la décision commune.", "每个智能体学习何时请求档案或放弃。尝试单步改进以比较联合决策。"],
    "The base model has no prerequisites. A panel must be unopened, affordable and requested by its owner. Stopping is always allowed.": ["Mô hình cơ sở không quy định thứ tự. Hồ sơ phải chưa mở, đủ ngân sách và do bên phụ trách yêu cầu. Luôn có thể dừng.", "Le modèle de base n’impose aucun préalable. Le dossier doit être fermé, abordable et demandé par son responsable. L’arrêt est toujours autorisé.", "基本模型无前置条件。档案须未打开、预算足够且由负责人请求。始终允许停止。"],
    "Reference comparison unavailable. Check that the matching reference-data.js is present.": ["Không thể so sánh. Kiểm tra tệp reference-data.js tương ứng.", "Comparaison indisponible. Vérifiez le fichier reference-data.js correspondant.", "无法比较，请检查匹配的 reference-data.js 文件。"],
    "Feasibility results unavailable. Check that the matching frontier-data.js is present.": ["Không có kết quả khả thi. Kiểm tra tệp frontier-data.js tương ứng.", "Résultats indisponibles. Vérifiez le fichier frontier-data.js correspondant.", "无法显示可行性结果，请检查匹配的 frontier-data.js 文件。"],
    "The replay could not load. Check that the matching team-data.js and ontology-data.js are present.": ["Không tải được mô phỏng. Kiểm tra tệp team-data.js và ontology-data.js tương ứng.", "Impossible de charger la simulation. Vérifiez les fichiers team-data.js et ontology-data.js correspondants.", "无法加载回放，请检查匹配的 team-data.js 和 ontology-data.js 文件。"]
  };
  const narrative = {
    prerequisite: [
      'Any construction prediction unlocks yarn. This hypothetical rule reduces feasible histories from {0} to {1}. It implies no causal link between panels.',
      'Mọi dự đoán về cấu trúc đều mở quyền xem sợi. Quy định giả định này giảm số lịch sử khả thi từ {0} xuống {1}. Quy định không hàm ý quan hệ nhân quả giữa các hồ sơ.',
      'Toute prédiction de structure débloque le fil. Cette règle expérimentale réduit les historiques possibles de {0} à {1}. Elle n’implique aucun lien causal entre les dossiers.',
      '无论结构预测为何，均可解锁纱线。该假设规则将可行历史从{0}个降至{1}个，并不意味着档案之间存在因果关系。'
    ],
    excluded: [
      'With the original access rules, {0} would give an expected loss of {1}. The prerequisite rules it out here.',
      'Theo quy định ban đầu, tổn thất kỳ vọng khi chọn {0} là {1}. Điều kiện tiên quyết hiện không cho phép lựa chọn này.',
      'Avec les règles initiales, le dossier {0} donnerait une perte espérée de {1}. Le préalable exclut cette option ici.',
      '在原始访问规则下，选择{0}的期望损失为{1}。当前的前置条件排除了该选项。'
    ],
    support: [
      '{0} matching July records. Probabilities include 1% uniform smoothing in the joint model.',
      'Có {0} hồ sơ tháng 7 phù hợp. Mô hình đồng thời sử dụng 1% phân phối đều để làm trơn xác suất.',
      'Dossiers de juillet correspondants · {0}. La loi jointe inclut 1 % de masse uniforme pour le lissage.',
      '共匹配{0}条7月记录。联合模型采用1%的均匀平滑。'
    ],
    sample: [
      'Reviewed {0} of {1} disagreements. Observed {2} harms and {3} benefits. The batch bounds allow at most {4} harms and at least {5} benefits.',
      'Đã xét {0} trên {1} ca bất đồng. Mẫu có {2} ca mất dự đoán đúng và {3} ca sửa đúng. Theo các cận, toàn bộ lô có tối đa {4} ca mất và tối thiểu {5} ca sửa đúng.',
      'Sur {1} désaccords, {0} ont été examinés. On observe {2} régressions et {3} corrections. Les bornes pour le lot indiquent au plus {4} régressions et au moins {5} corrections.',
      '已审核{1}例分歧中的{0}例。样本中有{2}例新增错误和{3}例纠正。按界限估计，整批至多有{4}例新增错误，至少有{5}例纠正。'
    ],
    reviewRule: [
      'With construction required before yarn, greedy errors rise from {0} to {1}. The repaired policy keeps the same predictions but opens one extra panel on {2} records.',
      'Khi phải xem cấu trúc trước sợi, số lỗi của quy tắc tham lam tăng từ {0} lên {1}. Quy tắc đã cải thiện giữ nguyên dự đoán nhưng mở thêm một hồ sơ cho {2} trường hợp.',
      'Si la structure doit précéder le fil, les erreurs de la stratégie gloutonne passent de {0} à {1}. La stratégie améliorée conserve ses prédictions mais ouvre un dossier de plus dans {2} cas.',
      '要求先看结构再看纱线后，贪心策略的错误数从{0}增至{1}。改进策略的预测不变，但在{2}条记录中多打开了一份档案。'
    ],
    delta: [
      '{0} minus greedy · {1}. Loss J is the error rate plus {2} times mean spend.',
      '{0} trừ quy tắc tham lam · {1}. Tổn thất J bằng tỷ lệ lỗi cộng {2} lần chi phí trung bình.',
      '{0} moins la stratégie gloutonne · {1}. La perte J est le taux d’erreur augmenté de {2} fois le coût moyen.',
      '{0}减去贪心策略 · {1}。损失 J 等于错误率加上平均开销的{2}倍。'
    ],
    references: [
      'The repaired policies made identical predictions on all {0} August records. Requiring construction before yarn changed greedy’s prediction on {1} records. A harm occurs when the repair is wrong and its reference is right.',
      'Các quy tắc đã cải thiện cho dự đoán giống nhau trên cả {0} hồ sơ tháng 8. Yêu cầu xem cấu trúc trước sợi làm thay đổi dự đoán tham lam trên {1} hồ sơ. Một ca mất dự đoán đúng xảy ra khi quy tắc mới sai còn đối chiếu đúng.',
      'Les stratégies améliorées donnent les mêmes prédictions pour les {0} dossiers d’août. Exiger la structure avant le fil modifie la prédiction gloutonne dans {1} cas. Il y a régression si la stratégie améliorée se trompe et que la référence a raison.',
      '两种改进策略在全部{0}条8月记录上预测相同。要求先看结构再看纱线使贪心策略在{1}条记录上的预测发生改变。改进策略判错而参考策略判对时记为新增错误。'
    ],
    explain: [
      'Of the {0} repair errors, the new greedy alone got {1} right and the old greedy alone got {2} right. That adds {3} harms. The gap between the bound and the actual count grew from {4} to {5}, accounting for the other {6}. The actual count alone crosses the {7}-case limit.',
      'Trong {0} lỗi của quy tắc đã cải thiện, có {1} ca chỉ quy tắc tham lam mới đúng và {2} ca chỉ quy tắc cũ đúng. Số ca mất vì vậy tăng {3}. Khoảng cách từ cận đến số thực tế tăng từ {4} lên {5}, giải thích {6} ca còn lại. Số mất thực tế đã vượt ngưỡng {7} ca.',
      'Sur les {0} erreurs de la stratégie améliorée, seule la nouvelle stratégie gloutonne a raison dans {1} cas et seule l’ancienne dans {2} cas. Cela ajoute {3} régressions. L’écart entre la borne et le décompte observé passe de {4} à {5}, ce qui explique les {6} cas restants. Le décompte lui-même dépasse la limite de {7} cas.',
      '改进策略的{0}个错误中，有{1}例仅新贪心策略判对，{2}例仅旧贪心策略判对。因此新增错误多了{3}例。上界与实际数量的差距从{4}增至{5}，解释了其余{6}例。实际数量本身已超过{7}例的限额。'
    ],
    cross: [
      'Keeping the old reference and the same reviewed records fixes the harm bound at {0}. The repair opens an extra panel on {1} records, raising the upper loss gap from {2} to {3}. This isolates cost. The original greedy tree opens yarn first, so it cannot run unchanged under the new rule.',
      'Giữ nguyên đối chiếu cũ và mẫu kiểm toán thì cận số ca mất vẫn là {0}. Quy tắc đã cải thiện mở thêm một hồ sơ cho {1} trường hợp, khiến cận trên chênh lệch tổn thất tăng từ {2} lên {3}. Đây là ảnh hưởng riêng của chi phí. Cây tham lam cũ mở hồ sơ sợi trước nên không thể dùng nguyên trạng theo quy định mới.',
      'À référence et dossiers examinés constants, la borne des régressions reste à {0}. La stratégie améliorée ouvre un dossier de plus dans {1} cas. La borne de l’écart de perte passe de {2} à {3} sous le seul effet du coût. L’ancien arbre glouton ouvre le fil en premier et doit donc être adapté à la nouvelle règle.',
      '保留原参考策略与已审核记录时，新增错误上界保持为{0}。改进策略在{1}条记录中多打开一份档案，使损失差上界从{2}升至{3}。这是纯费用效应。原贪心树首先查看纱线，无法在新规则下原样执行。'
    ],
    setup: [
      'Hold the repair fixed, require construction before yarn and cap spending at {0}. Review 25% of disagreements. A pair needs a negative upper loss gap and at most {1} harms at the upper bound.',
      'Giữ quy tắc đã cải thiện cố định, yêu cầu xem cấu trúc trước sợi và giới hạn chi phí ở {0}. Xét 25% số ca bất đồng. Để đạt, cận trên chênh lệch tổn thất phải âm và cận số ca mất không vượt {1}.',
      'Fixez la stratégie améliorée, imposez la structure avant le fil et limitez le coût à {0}. Examinez 25 % des désaccords. Il faut une borne négative pour l’écart de perte et une borne des régressions au plus égale à {1}.',
      '固定改进策略，要求先看结构再看纱线，费用上限为{0}。抽查25%的分歧。损失差上界必须为负，且新增错误数上界不得超过{1}。'
    ],
    separate: [
      'With a separate 5% allowance for each pair, the full posterior replay narrowly clears the loss test at {0}. Recomputed greedy exceeds the {1}-case harm limit.',
      'Với 5% cho từng cặp, phương án dùng toàn bộ hậu nghiệm vừa đủ đạt kiểm định về tổn thất ở mức {0}. Quy tắc tham lam tính lại vượt ngưỡng mất {1} ca.',
      'Avec 5 % pour chaque paire, la stratégie utilisant la loi a posteriori complète passe de justesse le test de perte à {0}. La stratégie gloutonne recalculée dépasse la limite de {1} régressions.',
      '每对分别采用5%时，完整后验回放以{0}勉强通过损失检验。重算贪心策略的新增错误超过{1}例的限额。'
    ],
    shared: [
      'Sharing 5% across the three pairs raises the full posterior upper gap to {0}. Only the cached replay clears both checks. The repair fails if all three references must be protected.',
      'Chia 5% cho ba cặp khiến cận trên chênh lệch của phương án dùng toàn bộ hậu nghiệm tăng lên {0}. Chỉ phương án lưu tạm đạt cả hai điều kiện. Quy tắc đã cải thiện không đạt nếu phải bảo vệ cả ba đối chiếu.',
      'La répartition des 5 % entre les trois paires porte la borne de l’écart avec la loi a posteriori complète à {0}. Seule la simulation avec mémorisation satisfait les deux critères. La stratégie améliorée échoue si les trois références doivent être protégées.',
      '三对共享5%会使完整后验回放的损失差上界升至{0}。只有缓存回放通过两项检查。若必须保护全部三个参考策略，则改进策略未通过。'
    ],
    full: [
      'Full information includes all four predictions. The recorded GSM stays hidden. A deterministic policy has a July floor of {0}.',
      'Đủ thông tin nghĩa là có cả bốn dự đoán. Định lượng ghi nhận vẫn bị ẩn. Với quy tắc tất định, mức thấp nhất tháng 7 là {0}.',
      'L’information complète donne les quatre prédictions. Le grammage réel reste masqué. En juillet, le minimum pour une stratégie déterministe est de {0}.',
      '完整信息包括全部四项预测。实际记录的克重仍然隐藏。7月确定性策略的最低值为{0}。'
    ],
    reduced: [
      'Only the candidate faces the lower cap. Each prediction costs {0}. All three reference policies keep their original budgets.',
      'Hạn mức thấp hơn chỉ áp dụng cho quy tắc mới. Mỗi dự đoán tốn {0}. Cả ba quy tắc đối chiếu giữ ngân sách ban đầu.',
      'Seule la stratégie candidate subit la baisse du plafond. Chaque prédiction coûte {0}. Les trois références conservent leurs budgets initiaux.',
      '仅候选策略的上限下调。每次预测费用为{0}。三个参考策略仍沿用原预算。'
    ],
    limits: [
      'The exact hypergeometric bounds allocate {0} to each tail. Joint coverage is at least {1} for each fixed design separately, conditional on this batch. The upper loss gap combines both bounds and the observed spending difference.',
      'Cận siêu bội chính xác phân bổ {0} cho mỗi đuôi. Trên lô cố định này, mỗi thiết kế được ấn định trước có độ bao phủ đồng thời ít nhất {1}. Cận trên chênh lệch tổn thất kết hợp hai cận và chênh lệch chi phí quan sát.',
      'Les bornes hypergéométriques exactes attribuent {0} à chaque queue. Conditionnellement à ce lot, la couverture conjointe atteint au moins {1} pour chaque plan fixé séparément. La borne de l’écart de perte combine les deux bornes et la différence de coût observée.',
      '精确超几何界为每个尾部分配{0}。给定该批记录，每个预先固定的设计各自具有至少{1}的联合覆盖率。损失差上界结合两个界限和实际开销差。'
    ],
    cost: [
      'The score adds the expected classification error to {0} times expected additional spend. Each new panel costs {1} budget units, adding {2} to the score. Previous spending is excluded.',
      'Điểm bằng sai số phân loại kỳ vọng cộng {0} lần chi phí tăng thêm kỳ vọng. Mỗi hồ sơ mới tốn {1} đơn vị ngân sách, làm điểm tăng {2}. Không tính chi phí đã chi.',
      'Le score additionne l’erreur de classification espérée et {0} fois le coût supplémentaire attendu. Chaque nouveau dossier coûte {1} unité de budget et ajoute {2} au score. Les coûts déjà engagés sont exclus.',
      '评分等于期望分类错误率加上预期新增开销的{0}倍。每份新档案花费{1}个预算单位，使评分增加{2}。已发生的开销不计入。'
    ]
  };
  const supported = ['en', 'vi', 'fr', 'zh'];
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
    document.documentElement.lang = language === 'zh' ? 'zh-Hans' : language;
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
