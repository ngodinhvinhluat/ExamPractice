# License và giá Azure Virtual Desktop
<!-- refs: license -->

Chi phí AVD gồm hai phần tách biệt:

1. **Quyền truy cập (license)**: theo người dùng hoặc theo OS của session host.
2. **Hạ tầng Azure**: compute, storage, networking, tính theo mức dùng.

Riêng dịch vụ AVD (broker, gateway, web client) không tính phí.

![Hai lớp chi phí. Lớp 1 phụ thuộc người dùng là ai và session host chạy OS gì. Lớp 2 luôn phải trả.](diagrams/license-layers.svg)

## 1. License theo OS của session host

| Session host chạy | Người dùng nội bộ cần | Ghi chú |
|---|---|---|
| **Windows 10/11 Enterprise** hoặc **multi-session** | Một trong các license: **Microsoft 365 E3/E5/A3/A5/F3/Business Premium**, **Windows Enterprise E3/E5**, Windows Education A3/A5, Windows VDA E3/E5 | Office 365 E1/E3 **không** có quyền Windows (Q17) |
| **Windows Server 2016/2019/2022/2025** | **RDS CAL** (per user hoặc per device) kèm **Software Assurance**, hoặc RDS User Subscription License | Quyền Windows client không dùng được cho Windows Server (Q11, Q287) |

**Mẹo chọn rẻ nhất:**
- Người dùng đã có M365 E3/E5 → không cần mua thêm gì.
- Chỉ có Office 365 E1/E3 → mua thêm **Windows Enterprise E3** (rẻ hơn M365 E5).
- App chỉ chạy trên Windows Server → RDS CAL.

## 2. Per-user access pricing: người dùng bên ngoài

License Microsoft 365/Windows chỉ dùng cho **người dùng nội bộ** của tổ chức. Với **khách hàng, đối tác, người dùng bên ngoài**, dùng **per-user access pricing**:

- **Bật ở cấp subscription** (Azure Virtual Desktop → Per-user access pricing → Enroll). Không bật theo host pool, user hay app group (Q264).
- Tính phí theo tháng cho **mỗi người dùng bên ngoài thực sự kết nối** trong tháng. Có hai mức: chỉ RemoteApp, hoặc Desktop + RemoteApp.
- Chỉ áp dụng cho session host **Windows client** (Windows 10/11 Enterprise, multi-session). **Windows Server vẫn cần RDS CAL** (Q166).
- **Không bao gồm hạ tầng**: vẫn trả compute, storage, networking (Q252).
- Một subscription có thể phục vụ cả người dùng nội bộ (dùng license sẵn có) và người dùng ngoài (per-user access), nên không cần tách subscription (Q171, Q255).

## 3. Gắn quyền license vào VM

Mỗi session host Windows client phải có thuộc tính **`LicenseType = Windows_Client`** (quyền multi-tenant hosting). Nếu không, Azure tính thêm phí license Windows vào giá VM.

| Cách đặt | Lệnh/thao tác |
|---|---|
| Portal khi tạo host pool | Tích "Confirm I have an eligible Windows license with multi-tenant hosting rights" (Q275) |
| PowerShell cho VM đã có | `$vm = Get-AzVM ...; $vm.LicenseType = "Windows_Client"; Update-AzVM -VM $vm ...` (Q61) |
| Kiểm tra | Properties của VM trên portal, hoặc `Get-AzVM` xem `LicenseType` (Q250) |

Windows Server dùng `Windows_Server` (Azure Hybrid Benefit nếu có license kèm SA).

## 4. Tổng kết theo dạng câu hỏi

| Tình huống | Đáp án |
|---|---|
| 500 user có O365 E1, host Windows 10 multi-session, rẻ nhất | Windows 10 Enterprise E3 |
| App chỉ chạy trên Windows Server (RemoteApp) | RDS CAL |
| Đối tác bên ngoài dùng RemoteApp | Per-user access pricing (bật trên subscription) |
| Người dùng ngoài trả những gì | Per-user access + compute + storage + networking |
| Session host tạo bằng ARM nhưng thiếu license | `Update-AzVM` với LicenseType |
