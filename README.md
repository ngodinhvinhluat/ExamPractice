# AZ-140 Luyện thi

Web học và thi thử AZ-140 (Azure Virtual Desktop), dựng từ bộ 342 câu đã chuyển sang Markdown/JSON.
HTML, CSS và JavaScript thuần, không cần build, không cần server.

## Chạy

Mở `index.html` bằng trình duyệt (Chrome, Edge, Firefox, Safari). Hoặc chạy server tĩnh bất kỳ:

```bash
python3 -m http.server 8000   # rồi mở http://localhost:8000
```

## Tính năng

- **Chế độ Học**: chọn đáp án là biết đúng sai ngay, kèm **lời giải tiếng Việt** cho cả 342 câu (vì sao đáp án đúng, vì sao các lựa chọn khác sai, link Microsoft Learn). Giải thích tiếng Anh gốc vẫn xem được trong mục thu gọn.
- **Vì sao các đáp án khác sai**: dưới lời giải của mỗi câu là danh sách từng đáp án sai kèm một lý do riêng (1.125 lựa chọn, gồm cả các ô Hotspot và lựa chọn thừa của câu kéo thả). Lý do của đáp án bạn chọn nhầm cũng hiện trong ô so sánh. Nội dung nằm trong `knowledge/why-not.md`; build báo lỗi nếu một đáp án sai chưa có lý do.
- **Kiến thức** (12 chủ đề): ghi chú tiếng Việt ngắn gọn có bảng so sánh, ví dụ tính toán và mẹo thi, ví dụ cách chọn dòng VM theo workload và chi phí, license, host pool, scaling, mạng, danh tính, RBAC, FSLogix và lưu trữ, image, ứng dụng, bảo mật, giám sát và BCDR. Có 18 sơ đồ (tự đổi màu theo giao diện sáng/tối) và 2 ví dụ tương tác: máy tính cỡ host pool (số host, max session limit, quota vCPU, chi phí 24/7 so với scaling plan) và mô phỏng load balancing breadth-first/depth-first có drain mode. Mỗi chủ đề có nút học các câu liên quan, và lời giải của mỗi câu có link về chủ đề tương ứng. Bản Markdown nằm trong `knowledge/`.
- **Học tương tác**: 101 câu **Kiểm tra nhanh** nằm cuối từng mục ghi chú (chọn là biết đúng sai, có giải thích) và 117 câu **Luyện tập từ đề** ở cuối mỗi bài, rút gọn từ câu thật trong đề, ghi số câu gốc để mở lại câu đầy đủ; 4 lab thực hành: **Scaling plan** (kéo các mốc ramp-up/peak/ramp-down, xem số host chạy theo giờ và cách tính), **FSLogix** (chọn kiểu join và nơi lưu, lab liệt kê các bước và kiểm tra registry bạn sửa, có sẵn các cấu hình lỗi hay gặp), **RBAC** (kéo thả role ít quyền nhất cho từng tình huống), **chọn license** (cây quyết định kèm tình huống đề).
- **Lab RDP, NSG, Policy hay CA** (`#/ctllab`): phân biệt RDP Properties, NSG, Policy (GPO/Intune, Azure Policy) và Conditional Access. Gồm bảng năm công cụ, mô phỏng kết nối, 30 yêu cầu phân loại nhanh và 19 câu kiểu đề. Dữ liệu ở `tools/control_lab.py`.
- **Thẻ nhớ** (191 thẻ, `#/cards`): ôn lặp lại theo hộp Leitner, thẻ nhớ được giãn lịch 1, 2, 4, 8, 16 ngày, thẻ quên quay lại ngay trong lượt. Hai cách ôn: **Lật thẻ** (`Space` lật, `1` `2` `3` tự chấm) hoặc **Chọn đáp án** (4 lựa chọn lấy từ mặt sau của các thẻ khác, phím `1`–`4`, chấm tự động).
- **Từ vựng đề thi** (`#/vocab`, mở từ tab Học): 403 từ và cụm từ tiếng Anh hay gặp trong đề (cụm từ yêu cầu như *minimize administrative effort*, động từ, từ nối, thuật ngữ AVD/Azure), mỗi mục có nghĩa tiếng Việt, mẹo đọc đề, câu ví dụ lấy từ đề và số câu chứa từ đó (bấm để học các câu đó). Tìm theo tiếng Anh hoặc tiếng Việt, lọc theo nhóm, chế độ ẩn nghĩa để tự kiểm tra, đánh dấu đã thuộc.
- **Chạm để xem nghĩa**: khi làm câu hỏi, các từ trong từ điển được gạch chân chấm (lần xuất hiện đầu tiên trong câu). Bấm vào từ là hiện nghĩa tiếng Việt ngay tại chỗ, kể cả từ nằm trong đáp án (bấm từ không chọn đáp án). Từ đã thuộc không gạch chân nữa. Nút **Aa Từ vựng** hoặc phím `V` để bật/tắt.
- **Từ của tôi**: gặp từ chưa có trong từ điển thì bôi đen từ đó trong câu hỏi (hoặc đáp án), bấm **＋ Thêm vào từ điển**, gõ nghĩa (trang gợi ý nghĩa của các từ đã có trong cụm, và có link Google Dịch). Từ được gạch chân màu cam ở mọi câu, nằm trong nhóm "Từ của tôi" của trang Từ vựng, sửa hoặc xóa được. Lưu trong trình duyệt cùng tiến độ (đi kèm khi xuất/nhập file).
- **Dịch câu hỏi**: nút **🇻🇳 Dịch** (hoặc phím `T`) hiện bản dịch tiếng Việt in nghiêng ngay dưới từng câu của đề, từng đáp án và các nhãn Hotspot/Kéo thả. Mặc định tắt để bạn tự đọc tiếng Anh trước. Tên sản phẩm, số liệu và lệnh không dịch.
- **Case study song ngữ**: ba case study Litware, Northwind, Contoso được dịch đầy đủ, chọn English / Song ngữ / Tiếng Việt ở đầu hộp thoại. Các bảng trong hình được chép lại thành bảng chữ có dịch (hình gốc vẫn xem được), và từ vựng vẫn gạch chân để bấm xem nghĩa.
- **Panel Kiến thức liên quan**: khi làm câu hỏi, bấm chủ đề trong lời giải (hoặc nút 📘 Kiến thức, phím `K`) để mở ghi chú ngay bên cạnh, tô sáng đoạn nhắc tới câu đang làm. Panel ẩn trong lúc thi.
- **Câu có đáp án đáng ngờ**: 37 câu có hộp "Lưu ý về đáp án". Với các câu mà đáp án của tài liệu gốc mâu thuẫn rõ với Microsoft Learn, web chấm theo đáp án đã sửa và vẫn ghi đáp án gốc.
- **Chế độ Thi**: đếm giờ (mặc định 50 câu, 100 phút), gắn cờ câu cần xem lại, bảng câu hỏi, chỉ hiện đáp án sau khi nộp. Hết giờ tự nộp. Kết quả theo domain, ngưỡng đạt 70%.
- **Tra Microsoft Learn như thi thật**: nút **📖 Microsoft Learn** (phím `L`) khi học và khi thi. Trên máy tính, Learn thật mở thành cửa sổ ở nửa phải màn hình, câu hỏi nằm bên trái; trên điện thoại mở tab mới. Đồng hồ thi vẫn chạy, trang đo giờ tra từng câu và báo khi quá 2 phút, phần kết quả tổng kết số câu tra, thời gian và tỉ lệ đúng. Chế độ Học có thêm gợi ý từ khóa nên gõ và ô dán link để so với trang mà lời giải dẫn. Tắt được trong phần thiết lập bài thi.
- **Hotspot / Kéo thả** (125 câu) làm trực tiếp trên web và được chấm tự động: ô `[answer choice]` thành dropdown, bảng Yes/No thành nút radio, câu bấm vào màn hình thành ô tick, kéo thả kéo được thật (hoặc bấm lựa chọn rồi bấm ô, tiện trên điện thoại). Khi xem đáp án, từng ô sai được đánh dấu kèm đáp án đúng; hình gốc vẫn xem được.
- **Lọc**: theo domain, loại câu, case study, từ khóa hoặc số câu; câu chưa làm, câu sai, câu đánh dấu. Bài thi có thể chia số câu theo trọng số domain của đề thật.
- **Ôn câu sai**: câu sai ở lần làm gần nhất tự vào danh sách ôn, làm đúng thì ra khỏi danh sách. Nút **Ghi nhớ câu sai** (Tổng quan, Học, trang kết quả) gom câu sai của mọi phiên vào một lượt Luyện ghi nhớ; câu nhớ xong cũng ra khỏi danh sách, sai lại thì vào lại.
- **Câu hay sai**: gom riêng câu sai từ 3 lần trở lên và đúng dưới một nửa số lần làm, câu sai nhiều nhất đứng trước.
- **Lab câu hay sai** (`#/hardlab`): mỗi câu quay lại nhiều lần, xen kẽ và đổi vị trí đáp án, cho đến khi đúng 3 lần liên tiếp. Kết quả lab lưu riêng, không tính vào số lần làm.
- **Lab các câu còn lại** (`#/restlab`): cùng cách luyện cho mọi câu không nằm trong Lab câu hay sai, chia lượt 5–50 câu, lọc theo domain.
- **Luyện ghi nhớ** (nút ở trang Học, `#/memo`): cùng cách luyện cho các câu đang lọc ở trang Học, đếm riêng từng lượt. Số câu xoay vòng (để trống thì câu đúng quay lại sau 4 rồi 8 câu khác) chỉnh được ở trang Học và trong hai lab, dùng chung một giá trị.
- **Bắt lỗi khi chọn sai**: trang lưu đáp án sai đã chọn, đếm số lần lặp lại, đặt cạnh đáp án đúng và gạch chân chỗ khác nhau.
- **Case study** (Litware, Northwind, Contoso): mở nội dung case trong cửa sổ ngay cạnh câu hỏi. Khi trộn ngẫu nhiên, các câu cùng case được xếp liền nhau.
- **Lưu tiến độ** trong trình duyệt (localStorage): thống kê từng câu, câu đánh dấu, lịch sử thi, phiên đang làm dở (tải lại trang không mất). Xuất/nhập file JSON để chuyển máy.
- Tra cứu câu hỏi, giao diện sáng/tối, dùng được trên điện thoại, phím tắt (`A`–`F`, `1`–`6`, `Enter`, `←` `→`, `S` đánh dấu, `R` gắn cờ).

## Cập nhật dữ liệu

`data/questions.js` và `img/` được sinh từ thư mục `az-140-md` (gồm `questions.json`, `cases.md`, `img/`), cộng với `tools/interactive_src.py` (lựa chọn và đáp án của từng câu Hotspot/Kéo thả, chép tay từ hình Answer area và hình đáp án) và `tools/solutions/` (lời giải tiếng Việt, `sNN.py` mỗi file một nhóm câu; `_refs.py` là danh sách link Microsoft Learn; thêm link mới thì thêm từ khóa tìm vào `tools/learn_queries.py`) và `knowledge/*.md` (ghi chú theo chủ đề; sơ đồ SVG trong `knowledge/diagrams/` sinh bằng `python3 tools/make_diagrams.py`, chèn vào ghi chú bằng `![chú thích](diagrams/ten.svg)`; ví dụ tương tác chèn bằng `<!-- widget: tên -->` (vmcalc, lbsim, scaleplan, fslogix, rbac, license); câu Kiểm tra nhanh đặt giữa `<!-- quiz -->` và `<!-- /quiz -->` với các dòng `? câu hỏi`, `- sai`, `+ đúng`, `= giải thích`; khối `<!-- quiz: de -->` là phần Luyện tập từ đề, dòng `@ 33` sau câu hỏi ghi câu gốc Q33; thẻ nhớ nằm trong `knowledge/cards.md`; từ vựng nằm trong `knowledge/glossary.md` (mỗi dòng `- từ = dạng khác | nghĩa | ghi chú`, câu ví dụ tự lấy từ đề); dòng `<!-- refs: ... -->` ở đầu file liệt kê các khóa trong `_refs.py`, câu hỏi nào có lời giải dùng một trong các khóa đó, hoặc được nhắc dạng `Q55` trong ghi chú, sẽ được gắn vào chủ đề; câu gắn với nhiều chủ đề chỉ nằm trong danh sách câu của chủ đề học sau cùng (theo số thứ tự bài), còn panel kiến thức cạnh câu hỏi vẫn mở đủ các bài liên quan):

```bash
python3 tools/build_data.py /đường/dẫn/az-140-md
```

Muốn chuyển một câu sang domain khác thì sửa trường `domain` trong `questions.json` rồi chạy lại lệnh trên.

Bản dịch câu hỏi nằm trong `tools/translations/vi.tsv` (mỗi dòng `câu tiếng Anh<TAB>bản dịch`, câu tách theo dấu câu như trang web). `python3 tools/translations/make_source.py` liệt kê các câu chưa dịch. Case study song ngữ nằm trong `tools/cases_bi.py`.

## Lưu ý

- Domain được gán tự động theo từ khóa nên vài câu có thể lệch domain.
- Đáp án Hotspot/Kéo thả lấy theo hình đáp án của tài liệu gốc, trừ các câu đã sửa (có ghi chú trong lời giải). Nếu thấy câu nào sai: câu Hotspot/Kéo thả sửa trong `tools/interactive_src.py`; câu trắc nghiệm sửa bằng tham số `ans=` trong `tools/solutions/sNN.py`; rồi chạy lại lệnh build.
- Lời giải được viết dựa trên tài liệu Microsoft Learn tại thời điểm soạn. Một số tính năng AVD thay đổi nhanh (app attach, Entra Kerberos cho tài khoản cloud-only, watermarking…), nên khi đề thi và tài liệu mới khác nhau thì lời giải có ghi chú.
- Nội dung câu hỏi lấy từ tài liệu ôn thi bên thứ ba, chỉ dùng để tự học. Repo để private.
