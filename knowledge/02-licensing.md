# License và giá Azure Virtual Desktop
<!-- refs: license -->

Bản thân dịch vụ AVD (broker, gateway, web client) **không tính phí**. Tiền phải trả khi dùng AVD chia thành hai lớp tách biệt, và đề thường hỏi xoáy vào ranh giới giữa hai lớp này:

1. **Quyền truy cập (license):** ai được phép dùng Windows trên session host. Lớp này phụ thuộc **người dùng là ai** (nhân viên hay người ngoài) và **session host chạy OS gì** (Windows client hay Windows Server).
2. **Hạ tầng Azure:** tiền compute, storage, networking. Lớp này **luôn phải trả** theo mức dùng, dù license thuộc loại nào.

![Hai lớp chi phí. Lớp 1 phụ thuộc người dùng là ai và session host chạy OS gì. Lớp 2 luôn phải trả.](diagrams/license-layers.svg)

Phần còn lại của bài đi qua lớp 1 theo từng trường hợp: nhân viên nội bộ, người dùng bên ngoài, rồi cách khai báo license trên VM.

## 1. Nhân viên nội bộ: license phụ thuộc OS của session host

Với nhân viên của chính tổ chức, câu hỏi đầu tiên là session host chạy loại Windows nào, vì hai loại cần hai kiểu license khác nhau.

**Session host chạy Windows client** (Windows 10/11 Enterprise hoặc multi-session). Người dùng cần một license có sẵn quyền dùng Windows Enterprise, cụ thể là một trong các gói:
- **Microsoft 365 E3/E5/A3/A5/F3/Business Premium**
- **Windows Enterprise E3/E5**, Windows Education A3/A5, Windows VDA E3/E5

Gói **Office 365 E1/E3** chỉ có Office, **không có quyền Windows**, nên không đủ (Q17).

**Session host chạy Windows Server** (2016/2019/2022/2025). Quyền Windows client ở trên không áp dụng cho Windows Server (Q11, Q287). Người dùng cần **RDS CAL** (theo user hoặc theo device) kèm **Software Assurance**, hoặc RDS User Subscription License.

Từ đó suy ra cách chọn rẻ nhất:
- Người dùng đã có Microsoft 365 E3/E5 → không cần mua thêm gì.
- Người dùng chỉ có Office 365 E1/E3 → mua thêm **Windows Enterprise E3**, rẻ hơn nâng lên Microsoft 365 E5.
- Ứng dụng chỉ chạy trên Windows Server → mua **RDS CAL**.

<!-- quiz -->
? Session host Windows 11 multi-session, người dùng có Office 365 E3. Mua thêm gì là rẻ nhất?
- Không cần mua gì
+ Windows Enterprise E3
- RDS CAL
= Office 365 không có quyền Windows (Q17). Windows Enterprise E3 là gói rẻ nhất có quyền.
? App chỉ chạy trên Windows Server 2022. Người dùng nội bộ cần license gì?
- Microsoft 365 E3
+ RDS CAL kèm Software Assurance
- Per-user access pricing
= Windows Server cần RDS CAL (hoặc RDS User Subscription). Quyền Windows client không áp dụng (Q11).
<!-- /quiz -->

## 2. Người dùng bên ngoài: per-user access pricing

Các license Microsoft 365 hay Windows ở mục 1 chỉ dùng cho **người dùng nội bộ** của tổ chức. Nếu công ty dùng AVD để cung cấp ứng dụng cho **khách hàng, đối tác, người dùng bên ngoài**, họ không thể "cho mượn" license nội bộ. Microsoft có một hình thức riêng cho trường hợp này là **per-user access pricing**:

- **Đăng ký ở cấp subscription** (Azure Virtual Desktop → Per-user access pricing → Enroll), không bật theo host pool, người dùng hay app group (Q264).
- Tính tiền theo tháng cho **mỗi người dùng bên ngoài thực sự kết nối** trong tháng đó. Có hai mức giá: chỉ RemoteApp, hoặc cả Desktop và RemoteApp.
- Chỉ áp dụng khi session host chạy **Windows client**. Nếu session host là **Windows Server thì vẫn cần RDS CAL** (Q166).
- Chỉ trả cho quyền truy cập, **không bao gồm hạ tầng**: compute, storage, networking vẫn trả riêng (Q252).
- Một subscription phục vụ được cả nhân viên (dùng license sẵn có) lẫn người dùng bên ngoài (per-user access), nên **không cần tách subscription** (Q171, Q255).

<!-- quiz -->
? Bật per-user access pricing ở đâu?
- Trên host pool
- Trên application group
+ Trên subscription
= Per-user access pricing đăng ký theo subscription (Q264).
? Per-user access pricing đã bao gồm những gì?
+ Chỉ quyền truy cập AVD cho người dùng bên ngoài
- Quyền truy cập và tiền compute
- Quyền truy cập, compute và storage
= Hạ tầng (compute, storage, networking) luôn trả riêng (Q252).
<!-- /quiz -->

## 3. Khai báo license trên VM

Có license rồi vẫn chưa đủ: Azure cần biết VM được chạy theo quyền license của bạn, nếu không Azure sẽ **tính thêm tiền license Windows vào giá VM**. Việc khai báo nằm ở thuộc tính **`LicenseType`** của VM:

- Session host Windows client: **`LicenseType = Windows_Client`** (quyền multi-tenant hosting).
- Session host Windows Server có license kèm SA: **`Windows_Server`** (Azure Hybrid Benefit).

| Khi nào | Làm thế nào |
|---|---|
| Tạo host pool trên portal | Tích ô "Confirm I have an eligible Windows license with multi-tenant hosting rights" (Q275) |
| VM đã tạo, thiếu LicenseType | PowerShell: `$vm = Get-AzVM ...; $vm.LicenseType = "Windows_Client"; Update-AzVM -VM $vm ...` (Q61) |
| Kiểm tra | Xem Properties của VM trên portal, hoặc `Get-AzVM` (Q250) |

<!-- quiz -->
? VM tạo bằng ARM template nhưng quên đặt quyền license. Sửa thế nào?
- Cài lại Windows trên VM
+ Đặt `LicenseType = Windows_Client` rồi chạy `Update-AzVM`
- Bật per-user access pricing
= Thiếu LicenseType thì Azure tính thêm phí Windows vào giá VM. Sửa bằng PowerShell (Q61).
<!-- /quiz -->

## 4. Tổng kết theo dạng câu hỏi

Gặp câu hỏi license, đi theo ba câu hỏi: người dùng là **nội bộ hay bên ngoài**? Session host là **Windows client hay Windows Server**? Người dùng **đang có license gì**?

| Tình huống | Đáp án |
|---|---|
| 500 người dùng có O365 E1, host Windows 10 multi-session, chọn rẻ nhất | Windows 10 Enterprise E3 |
| Ứng dụng chỉ chạy trên Windows Server (RemoteApp) | RDS CAL |
| Đối tác bên ngoài dùng RemoteApp | Per-user access pricing (bật trên subscription) |
| Người dùng bên ngoài phải trả những gì | Per-user access + compute + storage + networking |
| Session host tạo bằng ARM nhưng thiếu khai báo license | `Update-AzVM` với LicenseType |

**Thử tay:** đi theo cây quyết định, hoặc chọn một tình huống đề rồi tự tìm đáp án.

<!-- widget: license -->
