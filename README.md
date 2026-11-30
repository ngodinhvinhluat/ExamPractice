# AZ-140 Luyện thi

Web học và thi thử AZ-140 (Azure Virtual Desktop), dựng từ bộ 342 câu đã chuyển sang Markdown/JSON.
HTML, CSS và JavaScript thuần, không cần build, không cần server.

## Chạy

Mở `index.html` bằng trình duyệt (Chrome, Edge, Firefox, Safari). Hoặc chạy server tĩnh bất kỳ:

```bash
python3 -m http.server 8000   # rồi mở http://localhost:8000
```

## Tính năng

- **Chế độ Học**: chọn đáp án là biết đúng sai ngay, kèm giải thích và link tham khảo.
- **Chế độ Thi**: đếm giờ (mặc định 50 câu, 100 phút), gắn cờ câu cần xem lại, bảng câu hỏi, chỉ hiện đáp án sau khi nộp. Hết giờ tự nộp. Kết quả theo domain, ngưỡng đạt 70%.
- **Hotspot / Kéo thả** (125 câu): hiện hình Answer area, có ô ghi chú câu trả lời, sau đó lật hình đáp án và tự chấm Đúng/Sai.
- **Lọc**: theo domain, loại câu, case study, từ khóa hoặc số câu; câu chưa làm, câu sai, câu đánh dấu. Bài thi có thể chia số câu theo trọng số domain của đề thật.
- **Ôn câu sai**: câu sai ở lần làm gần nhất tự vào danh sách ôn, làm đúng thì ra khỏi danh sách.
- **Case study** (Litware, Northwind, Contoso): mở nội dung case trong cửa sổ ngay cạnh câu hỏi. Khi trộn ngẫu nhiên, các câu cùng case được xếp liền nhau.
- **Lưu tiến độ** trong trình duyệt (localStorage): thống kê từng câu, câu đánh dấu, lịch sử thi, phiên đang làm dở (tải lại trang không mất). Xuất/nhập file JSON để chuyển máy.
- Tra cứu câu hỏi, giao diện sáng/tối, dùng được trên điện thoại, phím tắt (`A`–`F`, `1`–`6`, `Enter`, `←` `→`, `S` đánh dấu, `R` gắn cờ).

## Cập nhật dữ liệu

`data/questions.js` và `img/` được sinh từ thư mục `az-140-md` (gồm `questions.json`, `cases.md`, `img/`):

```bash
python3 tools/build_data.py /đường/dẫn/az-140-md
```

Muốn chuyển một câu sang domain khác thì sửa trường `domain` trong `questions.json` rồi chạy lại lệnh trên.

## Lưu ý

- Domain được gán tự động theo từ khóa nên vài câu có thể lệch domain.
- Chữ đáp án của Hotspot/Kéo thả đọc bằng OCR, hình đáp án mới là chuẩn.
- Nội dung câu hỏi lấy từ tài liệu ôn thi bên thứ ba, chỉ dùng để tự học. Repo để private.
