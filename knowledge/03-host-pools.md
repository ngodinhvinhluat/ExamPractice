# Host pool, application group, workspace
<!-- refs: terms hostpool lb appgroups assignpersonal drain addhost publishapps validation updates -->

## 1. Các đối tượng chính

![Người dùng được gán vào app group, không gán vào host pool (trừ personal pool). App group phải đăng ký vào workspace thì mới hiện trong client.](diagrams/avd-objects.svg)

| Đối tượng | Vai trò | Quy tắc hay ra đề |
|---|---|---|
| **Host pool** | Tập session host **cùng image, cùng cỡ VM** | Mỗi pool một OS/image. Pool chỉ ở **một region** (metadata). Muốn Windows 11 thì cần pool mới (Q50). |
| **Application group** | Desktop (toàn màn hình) hoặc RemoteApp (từng ứng dụng) | Mỗi host pool có **tối đa 1 Desktop app group**, có thể nhiều RemoteApp app group. Mọi app group của một pool phải nằm chung **một workspace**. |
| **Workspace** | Thứ người dùng thấy trong client (feed) | App group chỉ đăng ký vào workspace **cùng location** với host pool (Q53). App group **chưa vào workspace thì không ai thấy** (Q123). |
| **Session host** | VM chạy AVD Agent + Boot Loader | Đăng ký vào pool bằng **registration token** (tối đa 27 ngày) (Q8, Q278). |

<!-- quiz -->
? Đã tạo RemoteApp app group và gán người dùng, nhưng họ không thấy app trong client. Thiếu gì?
- Role Desktop Virtualization Contributor
+ Đăng ký app group vào workspace
- Thêm một host pool
= App group chưa vào workspace thì không hiện trong feed (Q123).
? Một host pool có tối đa bao nhiêu Desktop app group?
+ 1
- 2
- Không giới hạn
= Mỗi host pool có tối đa một Desktop app group, nhưng có thể có nhiều RemoteApp app group.
? Registration token của host pool có hạn tối đa bao lâu?
- 24 giờ
- 7 ngày
+ 27 ngày
= Token đăng ký session host có hạn tối đa 27 ngày (Q8).
<!-- /quiz -->

## 2. Pooled và Personal

| | **Pooled** | **Personal** |
|---|---|---|
| Người/VM | Nhiều người dùng chung, multi-session | 1 người ↔ 1 VM cố định |
| OS thường dùng | Windows 10/11 **multi-session**, Windows Server | Windows 10/11 Enterprise |
| Load balancing | **Breadth-first / Depth-first** | Không có. Dùng **assignment**: Automatic (gán VM trống khi người dùng kết nối lần đầu) hoặc Direct (admin gán sẵn) |
| Max session limit | Có | Không áp dụng (luôn 1) |
| Gán user trực tiếp vào VM | Không | Có (Q189) |
| Chi phí | Thấp | Cao |

<!-- quiz -->
? Admin muốn gán sẵn từng người dùng vào một VM cố định. Chọn loại pool và assignment nào?
- Pooled, breadth-first
+ Personal, Direct assignment
- Personal, Automatic assignment
= Direct là admin gán sẵn. Automatic là hệ thống gán VM trống khi người dùng kết nối lần đầu.
<!-- /quiz -->

## 3. Load balancing

| Thuật toán | Phiên mới vào | Ưu điểm | Đề gợi ý bằng cụm từ |
|---|---|---|---|
| **Breadth-first** (mặc định) | Host có **ít phiên nhất** | Trải nghiệm đều, phiên được chia đều | "distribute evenly", "across all hosts" |
| **Depth-first** | Host có **nhiều phiên nhất nhưng chưa đạt max session limit** | Dồn tải, ít host phải chạy, rẻ | "until the max session limit is reached", "minimize cost" |

**Ví dụ:**
- 5 host, max 10, depth-first → 5 phiên đầu tiên vào **cùng một host**, sức chứa tối đa 50 (Q152).
- Bảng session host có một host 59 phiên, các host khác 0 → đang dùng **depth-first** (Q221).

Host **nhận phiên mới** khi: Available + **Drain mode Off** + chưa đạt max session limit (Q28).

**Thử mô phỏng:** bấm thêm người dùng để xem phiên mới vào host nào theo từng thuật toán. Bấm vào một host để bật hoặc tắt drain mode.

<!-- widget: lbsim -->

<!-- quiz -->
? 4 host, max session limit 10, depth-first. 3 phiên đầu tiên vào đâu?
- Mỗi phiên một host
+ Cùng một host
- Host có ít phiên nhất
= Depth-first dồn vào host nhiều phiên nhất chưa đạt max (Q152).
? Đề nói "distribute sessions evenly across all session hosts". Chọn thuật toán nào?
+ Breadth-first
- Depth-first
- Persistent
= Breadth-first đưa phiên mới vào host ít phiên nhất, nên phiên được chia đều.
<!-- /quiz -->

## 4. Drain mode và bảo trì

- **Drain mode** (Allow new sessions = No): **không nhận phiên mới**, phiên cũ vẫn chạy. Đây là cách đúng trước khi bảo trì (Q199).
- Không đúng: JIT, lock, xóa host khỏi pool, auto-shutdown (Q200, Q201, Q210, Q236).
- Đăng xuất người dùng: `Remove-AzWvdUserSession` (module **Az.DesktopVirtualization**) (Q141, Q196).

<!-- quiz -->
? Cần bảo trì một host mà không làm gián đoạn người đang dùng. Làm gì?
- Xóa host khỏi host pool
+ Bật drain mode cho host
- Bật JIT VM access
= Drain mode chặn phiên mới, phiên đang chạy vẫn giữ nguyên (Q199).
<!-- /quiz -->

## 5. Publish ứng dụng

- **RemoteApp app group**: nguồn app là **Start menu** hoặc **File path** (app cài sẵn trên host), hoặc **app attach** (app chỉ có mặt trong phiên) (Q167).
- Đổi tên hiển thị: `Update-AzWvdApplication -FriendlyName` (Q121).
- App đổi tên file .exe mỗi tháng: dùng `Remove-AzWvdApplication` rồi `New-AzWvdApplication` (Q131).
- Muốn mỗi phòng ban thấy app riêng **trong phiên desktop**: dùng **FSLogix App Masking**, không phải RemoteApp group (Q254).

<!-- quiz -->
? Mỗi phòng ban chỉ được thấy app của mình ngay trong phiên desktop. Dùng gì?
- Mỗi phòng ban một RemoteApp app group
+ FSLogix App Masking
- Mỗi phòng ban một workspace
= App Masking ẩn app theo user/group bên trong phiên desktop (Q254).
<!-- /quiz -->

## 6. Thêm session host

1. Tạo **registration key/token** trên host pool (portal, hoặc `New-AzWvdRegistrationInfo`).
2. Trên VM: với Windows Server thì cài role **RD Session Host** trước (Q291). Sau đó cài **AVD Agent** (nhập token) và **Boot Loader**.
3. **Không** cài sẵn AVD Agent trong image tùy chỉnh. Nên cài sẵn FSLogix, ứng dụng, language pack (Q329).

<!-- quiz -->
? Có nên cài sẵn AVD Agent trong image tùy chỉnh không?
- Có, để tiết kiệm thời gian
+ Không, vì agent cần registration token khi cài
- Có, nếu image đã Sysprep
= Agent và Boot Loader cài khi đăng ký host vào pool, bằng token (Q329).
<!-- /quiz -->

## 7. Cập nhật dịch vụ

- **Validation environment**: pool nhận bản cập nhật dịch vụ AVD **trước** các pool khác. Chọn pool **nhỏ** để ít ảnh hưởng (Q163, Q205).
- **Scheduled agent updates**: tối đa **2 maintenance window**, thử lại tối đa **4 lần** khi lỗi (Q234).

<!-- quiz -->
? Pool nào nên đặt làm validation environment?
+ Một pool nhỏ, để nhận bản cập nhật trước mà ít ảnh hưởng
- Pool lớn nhất, để thử với nhiều người
- Mọi pool cùng lúc
= Validation pool nhận bản cập nhật dịch vụ AVD trước các pool khác (Q163, Q205).
<!-- /quiz -->
