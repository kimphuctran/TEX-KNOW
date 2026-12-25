# TEX-KNOW — Testable Experiments & Knowledge

[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · **Tiếng Việt**

**Sampling disagreements to audit changes in textile specification recovery**  
Kim Duc Tran và [Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497) (tác giả liên hệ)

Bản thảo © 2026 Kim Duc Tran & Kim Phuc Tran · [Trích dẫn](CITATION.cff) · [Tài liệu nghiên cứu `e865a63`](https://github.com/kimphuctran/TEX-KNOW/tree/e865a6336c6fdd3ba6022fd51e1f57bad38ad3b0)

[Phòng nghiên cứu dệt kim](https://kimphuctran.github.io/TEX-KNOW/?lang=vi) · [Theo dõi một quyết định](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=vi#policy) · [Đánh giá chính sách tháng 7 trên hồ sơ tháng 8](https://kimphuctran.github.io/TEX-KNOW/?lang=vi#transfer) · [Mã nguồn và kết quả](https://github.com/kimphuctran/TEX-KNOW)

Nhóm sản xuất nên tra cứu hồ sơ nào để khôi phục nhóm định lượng vải dệt kim đã lưu? TEX-KNOW che giá trị GSM khi dự đoán. Bản thể học mô tả trường dữ liệu, người phụ trách từng nhóm và điều kiện truy cập.

Khi áp dụng yêu cầu xem cấu trúc vải trước khi xem thông tin về sợi trên dữ liệu tháng 8, nhóm tác nhân đã hiệu chỉnh vẫn mắc đúng **403 lỗi** như trước. Quy tắc tham lam dùng làm đối chứng lại thay đổi dự đoán trên **1.146 hồ sơ**. Số trường hợp đối chứng dự đoán đúng còn nhóm tác nhân dự đoán sai tăng từ **40 lên 209**. Vì thế, cùng một tập dự đoán có thể dẫn tới các kết luận thẩm định khác nhau.

## Điều gì thay đổi khi hạn chế quyền truy cập?

Trong [phép so sánh ban đầu](https://github.com/kimphuctran/TEX-KNOW/tree/f7ff012c18c04f6ebce3d1621970e2a08299906a), cả hai phương pháp đều tra cứu cấu trúc vải rồi đến thông tin sợi, với chi phí 0,50 tín dụng mỗi hồ sơ. Mô hình huấn luyện tháng 6 trên dữ liệu thô mắc 376 lỗi trong tháng 8. Quy tắc kết hợp hai nhãn dự đoán theo tần suất tháng 7 mắc 494 lỗi. Cả đầu vào và cách huấn luyện đều thay đổi. [Mã mô phỏng](study/access_cost.py) cho phép đối chiếu [kết quả so sánh theo cặp](study/results/access_pair.csv).

Trong [thí nghiệm đối chứng](study/controls/results/fitted.csv), các bộ giải mã Extra Trees (ET) dùng cùng nhãn tháng 7 và cùng cấu hình. X gồm các trường dữ liệu gốc đã mã hóa. P giữ điểm số từng lớp và nhãn dự đoán của mỗi mô hình tháng 6. X+P kết hợp cả hai. Từ Q16 đến Q2, số khoảng chia điểm giảm dần, còn nhãn dự đoán được giữ nguyên. D chỉ giữ các nhãn này.

| Đầu vào | X | X+P | P | Q16 | Q8 | Q4 | Q2 | D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Số lỗi tháng 8 | 366 | 273 | 269 | 333 | 471 | 419 | 474 | 494 |

Trên cả 4.300 hồ sơ tháng 8, P mắc ít lỗi hơn mô hình gốc. Riêng 1.168 hồ sơ có mã lô mới, P mắc 146 lỗi, cao hơn 125 lỗi của mô hình gốc. Với D, ngay cả [quy tắc tất định tốt nhất khi đã biết toàn bộ nhãn](study/controls/results/floors.csv) cũng làm mất ít nhất 160 dự đoán đúng trước đó, vượt ngưỡng 86.

Trong tệp CSV, H tương ứng với D. Khi giữ cùng bộ phân loại tháng 7, việc bổ sung điểm số tháng 6 vào X đã giảm được 93 trong số 97 lỗi chênh lệch. Trên nhóm mã lô mới, P vẫn ít lỗi hơn X của tháng 7 (146 so với 183). Thứ hạng chỉ đảo khi so với mô hình gốc tháng 6. Phân tích khám phá này dùng lại dữ liệu tháng 8. Cần một mẫu thu thập sau đó để xác nhận độc lập.

[Thí nghiệm chọn truy vấn thích ứng](study/controls/results/adaptive_control.csv) sử dụng các nhãn dự đoán. Với hai truy vấn mỗi hồ sơ, cặp cố định mắc 494 lỗi, còn cách chọn thích ứng mắc 531 lỗi. Khi giới hạn cây quyết định ở tối đa ba truy vấn, số lỗi là 377. Khi cho phép tối đa bốn truy vấn, số lỗi là 403.

Trong đối chứng chính, tác nhân đơn, nhóm đã hiệu chỉnh và quy hoạch động có cùng chuỗi truy vấn. [Một lần chuyển trách nhiệm](study/results/access_cost.csv) được tính khi hai truy vấn liên tiếp thuộc hai người phụ trách khác nhau. [Phụ phí](study/results/access_switch.csv) là giả định để phân tích độ nhạy.

Khi giữ nguyên dự đoán của ứng viên, việc giữ lại dự đoán cũ hay tính lại đối chứng dẫn đến kết luận trái ngược ở cả bốn tuần với đầy đủ nhãn và ở sáu trong tám [nhóm theo tuần và mã lô](study/results/reference_strata.csv). Trong 169 dự đoán đúng bị mất thêm, 89 thuộc nhóm 1.168 dòng có mã lô mới.

[Chỉ 13 trong 81 dòng ghi nhận lượng hàng bị loại dương](study/results/outcome_check.csv) nằm trong 1.074 bất đồng với đối chứng tính lại. Có 1.797 dòng để trống trường này. Thí nghiệm chưa đo khả năng phát hiện lỗi vật lý. Chạy `python study/check_extensions.py` để kiểm tra các kết quả tổng hợp.

## Lấy mẫu để đánh giá thay đổi quy trình

Lệnh `python reproduce.py` kiểm tra phép tính từ số liệu tổng hợp. Mỗi phương án cố định lấy một mẫu gồm 10%, 25% hoặc 50% các trường hợp bất đồng. Phương án theo từng đợt chia mức sai số 5% cho ba lần kiểm tra liên tiếp, rồi kiểm tra toàn bộ nếu cần. Khi phát hiện quyết định đúng thứ 87 bị mất, có thể dừng ngay mà vẫn giữ nguyên kết luận với mọi thứ tự lấy mẫu. Với quy trình đối chứng được tính lại, số nhãn cần kiểm tra trung bình giảm từ 1.074 xuống 445,36. Hai đối chứng còn lại giữ nguyên số nhãn. Kết quả chỉ áp dụng cho tập hồ sơ dệt kim đã xét.

[operating.py](study/operating.py) → [operating.csv](study/results/operating.csv) · [curtailment.py](study/curtailment.py) → [curtailment.csv](study/results/curtailment.csv)

## Khám phá tri thức khoa học với HCLM

Tôi nghiên cứu cách chọn quan sát có khả năng bác bỏ một giả thuyết và xác định khi nào bằng chứng đủ mạnh để thay đổi quy trình. Với Human-Centered Learning Mechanics (HCLM), con người đặt mục tiêu cải thiện, xác định những gì cần bảo vệ và quyết định khi nào nên dừng.

**Những câu hỏi còn lại sau dự báo**

Mô hình hộp đen có thể xếp hạng các kết quả có khả năng xảy ra. Phân tích đóng góp của từng biến có thể giải thích thứ hạng đó. Chỉ dựa vào hai thông tin này, ta chưa biết phép đo tiếp theo có đáng chi phí hay không, những quyết định đúng nào sẽ bị mất và ai có quyền phê duyệt thay đổi.

**Cách tôi kiểm tra một đề xuất**

Trước khi xem kết quả, hãy nêu các giả thuyết cạnh tranh, phép thử khả thi và giới hạn rủi ro. So sánh việc thử tiếp với dừng lại. Ghi rõ bằng chứng nào sẽ đảo ngược quyết định, rồi để người phụ trách chấp thuận, hoãn hoặc từ chối. Ngay cả khi mô hình dự báo khó diễn giải, ta vẫn có thể kiểm tra quy tắc ra quyết định.

**Kết quả của nghiên cứu này**

Trên hồ sơ dệt kim, cùng 403 lỗi dự đoán lại dẫn đến hai kết luận kiểm toán trái ngược. Sự khác biệt đến từ cách thực hiện quy trình cũ sau khi quyền truy cập hồ sơ sợi thay đổi. Thử nghiệm kiểm tra quy tắc xét duyệt trên một tập hồ sơ cố định. Dữ liệu này chưa xác định nguyên nhân vật lý của khuyết tật.

**Hướng kiểm chứng tiếp theo**

Trong tái chế dệt may, việc nhận diện xơ có thể tiêu hao mẫu quý. Với sợi pha, có thể so sánh giá trị của phép đo thành phần với kiểm tra cấu trúc vải trước khi cắt thêm mẫu. Trong nhuộm, có thể thử xem điều kiện bể nhuộm hay thành phần xơ giải thích sai lệch màu tốt hơn, rồi lặp lại trên các lô độc lập.

[Bài nghiên cứu HCLM](https://arxiv.org/abs/2605.22940) · [Mô hình diễn giải được và hộp đen](https://arxiv.org/abs/1811.10154) · [Chương trình nghiên cứu](https://sites.google.com/view/kim-phuc-tran)

[Phân tích độ nhạy](study/results/sensitivity.csv) gồm 176 lần huấn luyện hai tác nhân và 44 lần huấn luyện một tác nhân. Khi có ràng buộc thứ tự và đủ ngân sách, cập nhật phối hợp làm tăng tổn thất tính cả chi phí trên dữ liệu tháng 8 trong 15/44 lần huấn luyện nhóm. Kết quả tốt hơn trên mô hình đã khớp có thể không lặp lại trên dữ liệu về sau. Kiểm tra số liệu tổng hợp bằng `python study/sensitivity.py --verify`.

## Thử nghiệm trên giao diện

1. [Chạy lại chính sách của nhóm đã huấn luyện](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=vi#policy). Chọn kết quả dự đoán của một nhóm dữ liệu để xem yêu cầu tiếp theo, chi phí của các phương án khác và ngân sách còn lại.
2. [Thử hiệu chỉnh một bước](https://kimphuctran.github.io/TEX-KNOW/team.html?policy=repair&lang=vi#policy). Chính sách này mở hồ sơ sợi trước. [Yêu cầu xem cấu trúc trước sợi](https://kimphuctran.github.io/TEX-KNOW/team.html?policy=repair&access=ordered&lang=vi#policy) rồi quan sát thay đổi ở quyết định đầu tiên.
3. [Khám phá bản thể học](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=vi#ontology), [so sánh ba quy trình đối chứng](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=vi#references) hoặc [thay đổi ngân sách](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=vi#frontier).
4. [Thẩm định một thay đổi được đề xuất](https://kimphuctran.github.io/TEX-KNOW/team.html?lang=vi#review). Quyết định phê duyệt minh họa chỉ có hiệu lực trong trình duyệt.

Cả hai trang đều dùng được khi ngoại tuyến. Giải nén kho mã, giữ các tệp JavaScript, CSS và SVG trong cùng thư mục với các tệp HTML rồi mở `index.html`.

## Dữ liệu và mô hình quyết định

Nghiên cứu sử dụng [Knitting-dataset, phiên bản 1](https://doi.org/10.17632/vs2vjzkw5h.1) của Toufique Ahmed, công bố trên Mendeley Data năm 2025 theo giấy phép [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Bài báo về bộ dữ liệu](https://doi.org/10.1016/j.dib.2025.111873) mô tả các hồ sơ sản xuất. Tệp Excel gốc ghi năm 2022 trong khi phần mô tả trên kho dữ liệu ghi năm 2023. Chúng tôi sử dụng thứ tự ngày và tháng trong tệp gốc.

| Tập dữ liệu | Số hồ sơ | Mục đích |
|---|---:|---|
| Tháng 6 | 4.401 | Huấn luyện bộ mã hóa và bộ phân loại cho từng nhóm dữ liệu |
| Tháng 7 | 3.868 | Ước lượng phân phối đồng thời và chọn chính sách |
| Tháng 8 | 4.300 | Đánh giá các chính sách đã chốt |
| Lô mới trong tháng 8 | 1.168 | Đánh giá khả năng chuyển giao trên hồ sơ có mã lô. Sau khi tách chuỗi mã tại dấu phẩy, không mã thành phần nào từng xuất hiện trong tháng 6 hoặc tháng 7 |

Ba tháng có tổng cộng 12.569 hồ sơ. Hàng cuối là tập con của tháng 8. Biến đích là định lượng vải đã ghi trong hồ sơ, tính bằng gam trên mét vuông (GSM), chia thành ba khoảng ≤140, trên 140 đến 200 và trên 200. Kết quả cho biết khả năng khôi phục thông số này. Quy tắc truy cập, đơn giá và ngân sách là giả định thực nghiệm. Nghiên cứu chưa đo mức tiết kiệm vật tư hay thay đổi hiệu suất của người vận hành.

| Người phụ trách | Nhóm dữ liệu | Trường đầu vào |
|---|---|---|
| Tác nhân A | Máy dệt | Hãng, đường kính và cấp máy |
| Tác nhân A | Cấu trúc | Cấu trúc vải |
| Tác nhân B | Sợi | Chi số và thành phần sợi |
| Tác nhân B | Vòng sợi | Thông số vòng sợi |

[Bản thể học JSON-LD](study/ontology.jsonld) liên kết các nhóm dữ liệu này với trường thông tin và quyền truy cập. Trong quy trình có thứ tự, phải xem cấu trúc trước khi xem hồ sơ sợi. Mỗi nhóm chỉ được mở một lần với chi phí 0,25 đơn vị. Tổng chi trên từng nhánh quyết định phải nằm trong hạn mức. So sánh chính đặt hạn mức bằng 1 và dùng **J = tỷ lệ lỗi phân loại + 0,10 × mức chi tiêu trung bình**.

Mỗi nhóm dữ liệu trả về một dự đoán về khoảng định lượng vải. Bốn kết quả, mỗi kết quả có ba giá trị, tạo thành 81 bộ dự đoán có thể xảy ra. Phân phối dùng để lập kế hoạch kết hợp 99% phân phối thực nghiệm tháng 7 và 1% phân phối đều trên 243 tổ hợp giữa bộ dự đoán và lớp thực. [Thuật toán huấn luyện nhóm](study/team.py) chạy 64 lượt và luân phiên quyền ưu tiên. Một bước cập nhật phối hợp so sánh tất cả các lựa chọn tra cứu hợp lệ và phương án dừng, với giả định các quyết định tiếp theo tuân theo chính sách đã học.

## Đọc kết quả

### Điều gì thay đổi khi hạn chế quyền truy cập?

| Chạy lại trên hồ sơ tháng 8 | Thứ tự tùy chọn | Cấu trúc trước sợi |
|---|---:|---:|
| Yêu cầu đầu tiên của nhóm đã hiệu chỉnh | Sợi | Cấu trúc |
| Số lỗi của nhóm đã hiệu chỉnh | 403 | 403 |
| Mức chi tiêu trung bình | 0,44959 | 0,54087 |
| Số lỗi của quy tắc tham lam | 532 | 1.029 |
| Số quyết định đúng của quy tắc tham lam bị mất | 40 | 209 |
| Cận trên từ kiểm toán cố định một phần tư số trường hợp bất đồng | 50 | 256 |

[So sánh quy trình](study/results/ontology_comparison.csv) · [Đối chiếu các trường hợp đúng và sai](study/results/overlap.csv) · [12 quy tắc truy cập ở hai mức ngân sách](study/results/ontology_edges.csv)

Hai chính sách đã hiệu chỉnh cho cùng dự đoán trên cả 81 bộ kết quả. Chính sách có ràng buộc thứ tự mở thêm một nhóm dữ liệu trên 1.570 hồ sơ tháng 8. Trong 403 trường hợp dự đoán sai, cả hai quy tắc tham lam đều đúng ở 28 trường hợp, chỉ quy tắc gốc đúng ở 12 trường hợp và chỉ quy tắc tính lại theo thứ tự mới đúng ở 181 trường hợp. Cả hai đều sai ở 182 trường hợp còn lại. Hai cận trên chênh nhau 206 do số quyết định đúng bị mất tăng 169 và khoảng cách từ số quan sát đến cận kiểm toán tăng 37.

Khi không có yêu cầu xem trước, nhóm tác nhân ban đầu mắc 430 lỗi. Sau bước cập nhật phối hợp, giá trị hàm mục tiêu tháng 8 bằng kết quả của mô hình một tác nhân và quy hoạch động. Một [bộ phân loại cố định](study/results/knit_fixed.csv) dùng trực tiếp dữ liệu gốc về cấu trúc và sợi mắc 376 lỗi với mức chi 0,50. Trong so sánh này, cả cách biểu diễn dữ liệu lẫn quy tắc thu thập thông tin đều thay đổi.

### Chính sách chuyển giao hiệu quả đến đâu?

Với mỗi đối chứng, lỗi mới là trường hợp đối chứng đúng còn chính sách đề xuất sai. Chia số lỗi mới cho tổng số hồ sơ để tính tỷ lệ. **H** trong bảng là tỷ lệ lớn nhất trong ba đối chứng. Cả ba đều tuân thủ yêu cầu xem cấu trúc trước sợi.

- **G1** tính lại các lựa chọn tham lam theo quy tắc truy cập mới.
- **L0** trả chi phí cho bước xem trước và giữ nguyên các quyết định của quy trình cũ.
- **P0** mua cùng nhóm dữ liệu như L0 và dự đoán dựa trên tất cả kết quả đã mua.

| Phương án chọn trên dữ liệu tháng 7 | H tháng 8 | J tháng 8 | H lô mới | J lô mới |
|---|---:|---:|---:|---:|
| Tổn thất ước lượng tối thiểu | 4,860% | 0,14781 | 8,219% | 0,17038 |
| Phân phối đồng thời ước lượng | 3,306% | 0,18041 | 6,358% | 0,20653 |
| TV chung với bán kính 0,05 | 3,903% | 0,18398 | 6,028% | 0,20285 |
| Xác suất chính xác của từng nhóm | 5,543% | 0,18854 | 6,315% | 0,20247 |
| Xác suất chính xác của cả sáu cặp | 3,193% | 0,16252 | 3,986% | 0,15681 |
| Sáu cặp và TV tiên nghiệm với bán kính 0,05 | 2,899% | 0,15557 | 4,885% | 0,16795 |

[Kết quả tối ưu hóa](study/results/dro_training.csv) · [Chạy lại toàn bộ chính sách đã chốt](study/results/dro_replay.csv) · [Đường cong độ nhạy](study/results/dro_frontier.csv) · [Dịch chuyển phân phối](study/results/dro_coverage.csv)

Quy tắc thứ nhất tối thiểu hóa J trên mô hình đã khớp. Năm quy tắc còn lại trước hết tối thiểu hóa tỷ lệ lỗi mới lớn nhất trên tập phân phối đã chọn, sau đó tối thiểu hóa J với giới hạn này. Mọi tỷ lệ đều tính trung bình theo xác suất của từng lựa chọn ngẫu nhiên trong chính sách. Xác suất của từng nhóm và từng cặp đều có điều kiện theo khoảng định lượng vải thực. TV là khoảng cách biến phân toàn phần. TV chung cho phép thay đổi toàn bộ phân phối. TV tiên nghiệm cho phép thay đổi tần suất của các khoảng định lượng vải.

Mức H tối thiểu trên mô hình tháng 7 là 2,3865% khi biết phân phối đồng thời, 6,0620% khi biết chính xác từng xác suất biên và 3,0512% khi biết chính xác các phân phối cặp. Đây là giới hạn trong giai đoạn thiết kế. Bảng trình bày kết quả sau chuyển giao. Cả hai phân phối đánh giá tháng 8 đều nằm ngoài toàn bộ 21 tập bất định đã thử. Các phép phân tích độ nhạy này không bảo đảm hiệu quả trong sản xuất tương lai.

### Quy trình thẩm định hoạt động thế nào?

Giao diện dùng cận siêu bội với cỡ mẫu cố định, rút từ các trường hợp hai quy trình dự đoán khác nhau. Trong ví dụ, cận trên của chênh lệch tổn thất gồm chi phí phải âm nghiêm ngặt và tỷ lệ lỗi mới không được vượt quá 2%, tức tối đa 86 trường hợp trong tháng 8. Đủ điều kiện để xem xét và được người dùng phê duyệt là hai bước riêng.

[Phép kiểm toán thứ hai](study/audit_joint.py) dùng xác suất đuôi chính xác trên tổng thể hữu hạn để kiểm tra cả số quyết định đúng bị mất và hiệu có dấu giữa số quyết định đúng bị mất và số quyết định sai được sửa. [Kế hoạch cỡ mẫu cố định](study/results/audit_joint_fixed.csv) dùng mức ý nghĩa 0,05. [Kế hoạch theo lịch](study/results/audit_joint_schedule.csv) sắp xếp ngẫu nhiên các trường hợp bất đồng một lần và cho phép kết luận đạt sớm tại các mốc 10%, 25% và 50%, mỗi mốc ở mức 1/60. Nếu vẫn chưa kết luận được, kiểm tra toàn bộ trường hợp bất đồng. Cần xác định trước lịch kiểm tra. Kết quả chỉ áp dụng cho một nhật ký cố định và không cho phép rút mẫu mới nhiều lần cho tới khi đạt.

## Tái lập nghiên cứu

Chạy các lệnh sau tại thư mục gốc của kho mã đã giải nén, với quyền ghi tệp. Đã kiểm tra với Python 3.12 và Node.js 24. Chạy Python ở chế độ bình thường để giữ các câu lệnh kiểm tra `assert`.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-team.js
node test-ontology.js
node test-reference.js
node test-transfer.js
```

Lệnh Python mặc định kiểm tra cây chính sách đã lưu, bản thể học, ràng buộc ngân sách, bốn chứng chỉ dùng số học hữu tỷ và kết quả chạy lại. Lệnh này cũng tính lại các bảng kiểm toán trên nhật ký hữu hạn. Các tập lệnh Node kiểm tra dữ liệu và chức năng điều khiển của giao diện. Các lệnh trên chỉ cần dữ liệu tổng hợp công khai. Hai phép kiểm tra chỉ cần thư viện chuẩn Python là `python study/check_frontier.py` và `python study/check_transfer.py`.

| Lệnh | Nội dung tính lại |
|---|---|
| `python reproduce.py --transfer` | Giải lại bài toán chuyển giao từ [bảng đếm các bộ dự đoán](study/results/frontier_inputs.json), chạy 130 quy tắc trên bốn bảng, vẽ lại hình và tạo lại dữ liệu giao diện. |
| `python reproduce.py --workbook /path/to/production.xlsx` | Kiểm tra tệp Excel gốc, tạo bản trích xuất cục bộ, huấn luyện lại bộ phân loại và chính sách, chạy tối ưu hóa và kiểm toán, tạo lại toàn bộ hình và dữ liệu giao diện. |
| `python reproduce.py --refit` | Tính lại toàn bộ từ bản trích xuất cục bộ đã tạo bằng tùy chọn `--workbook`. |
| `python reproduce.py --controls` | Tính lại và kiểm tra các đối chứng cùng điều kiện từ bản trích xuất cục bộ đã chuẩn bị. |
| `python build-transfer.py` | Cập nhật riêng sáu chính sách hiển thị từ tệp CSV chứa kết quả chạy lại. |

Để huấn luyện lại toàn bộ, tải **tệp Excel gốc gồm 21 cột** từ [Mendeley Data](https://doi.org/10.17632/vs2vjzkw5h.1). Tệp CSV đã xử lý có cấu trúc khác. [Công cụ chuyển đổi](study/knit_source.py) kiểm tra mã băm SHA-256, chuẩn hóa văn bản và đánh dấu lô mới trước khi loại bỏ chuỗi mã lô đầy đủ. Bản trích xuất và nhật ký từng hồ sơ được giữ cục bộ. Kho công khai chứa kết quả tổng hợp, quy tắc quyết định và các đường đi mô phỏng qua chính sách đã học.

Đặt `WORKERS=1` trước khi huấn luyện lại toàn bộ để giới hạn việc huấn luyện song song. Khi có nhiều nghiệm đồng hạng, bộ giải số có thể chọn các chính sách khác nhau. [Các quy tắc đã lưu](study/results/dro_rules.json) xác định chính xác quyết định được báo cáo. [Phân tích nghiệm gần đồng hạng](study/results/dro_ties.csv) đánh giá các phương án gần tối ưu trên hai mẫu tháng 8. Các hình tạo ra được lưu trong thư mục cục bộ `paper/`.

---

Kim Duc Tran & Kim Phuc Tran · GEMTEX, ENSAIT, Université de Lille · International Chair in Data Science and Explainable Artificial Intelligence, Dong A University · [TEX-KNOW trên GitHub](https://github.com/kimphuctran/TEX-KNOW)
