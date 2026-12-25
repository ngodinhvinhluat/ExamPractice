# Bảo mật và trải nghiệm phiên
<!-- refs: rdp security screencap watermark defender wdac applocker intune intunecfg policy locks remotefx -->

Khi cần giới hạn hay bảo vệ một thứ gì trong AVD, câu hỏi đầu tiên luôn là: **cấu hình ở đâu?** Có hai nơi chính, và đề rất hay đưa đáp án ở sai nơi để bẫy:

- **RDP Properties** trên host pool chỉ điều khiển **kết nối giữa client và session host**: chuyển hướng clipboard, ổ đĩa, âm thanh, màn hình hiển thị, cách xác thực.
- Mọi thứ **diễn ra bên trong Windows** của session host (thời gian phiên, ứng dụng nào được chạy, chống chụp màn hình, antivirus…) được cấu hình **trên session host**, bằng GPO, Intune hoặc chính sách AVD.

![RDP Properties chỉ điều khiển kết nối. Thứ gì chạy trong Windows thì cấu hình trên session host.](diagrams/where-settings.svg)

Bài đi từ RDP Properties, sang GPO giới hạn thời gian phiên, chống rò rỉ dữ liệu, kiểm soát ứng dụng và cấu hình máy, bảo vệ máy bằng Defender, và cuối cùng là đo hiệu năng hiển thị.

## 1. RDP Properties: điều khiển kết nối

RDP Properties là danh sách thiết lập dạng `tên:kiểu:giá trị`, đặt trên host pool và áp cho mọi kết nối vào pool đó:

| Nhóm | Ví dụ | Câu |
|---|---|---|
| Chuyển hướng thiết bị | Clipboard `redirectclipboard:i:0`, ổ đĩa `drivestoredirect:s:` (`*` = mọi ổ, kể cả USB cắm sau), âm thanh `audiomode:i:2` (tắt âm thanh) | Q122, Q217, Q338, Q364 |
| Hiển thị | Tỉ lệ `desktopscalefactor:i:125`, độ phân giải `desktopwidth/desktopheight`, nhiều màn hình | Q57, Q185 |
| Xác thực (Advanced/Custom) | `targetisaadjoined:i:1`, `enablerdsaadauth:i:1` | Q261 |

Vì chỉ điều khiển kết nối, **RDP Properties không làm được**: idle timeout, giới hạn thời lượng phiên, lọc Internet, chặn chạy ứng dụng (Q70, Q75). Những việc này thuộc các mục dưới.

<!-- quiz -->
? Muốn tắt clipboard giữa client và phiên AVD. Cấu hình gì?
+ RDP Property `redirectclipboard:i:0`
- GPO Session Time Limits
- Conditional Access
= Chuyển hướng thiết bị là việc của RDP Properties (Q122).
? RDP Properties có đặt được idle timeout cho phiên không?
- Có
+ Không, dùng GPO Session Time Limits hoặc Intune
- Có, bằng `audiomode`
= RDP Properties không làm được idle timeout hay giới hạn thời lượng phiên (Q70, Q75).
<!-- /quiz -->

## 2. Giới hạn thời gian phiên bằng GPO

Thời gian phiên do Windows trên session host quản lý, nên cấu hình bằng GPO tại: *Administrative Templates → Windows Components → Remote Desktop Services → Remote Desktop Session Host → **Session Time Limits***.

- Muốn **đăng xuất ngay khi người dùng ngắt kết nối**: *Set time limit for disconnected sessions* = **Immediately** (Q93). Các nhánh khác như Security, Remote Session Environment, Connections không làm được việc này (Q91, Q92, Q94).
- Idle timeout và giới hạn phiên đang hoạt động có ở **cả Computer Configuration và User Configuration**. Khi hai bên khác nhau thì **Computer thắng** (Q106).
- Muốn **đăng xuất** khi hết giờ rảnh thay vì chỉ ngắt kết nối, bật thêm *End session when time limits are reached*. Chỉ có một host thì dùng Local Group Policy Editor ngay trên máy đó (Q362).
- Đây là GPO trong **domain mà session host join**, link vào OU chứa session host. Ví dụ giới hạn phiên đang hoạt động 3 giờ: *Set time limit for active Remote Desktop Services sessions* trong GPO của contoso.com. RDP Properties của host pool, workspace hay JIT đều không có cài đặt này (Q135).

GPO nào áp được cho session host phụ thuộc kiểu join:
- Host join **Entra Domain Services**: sửa GPO có sẵn **AADDC Computers** hoặc **AADDC Users** (Q68, Q69).
- Host join **AD on-prem**: dùng GPO trong domain. Nếu GPO link vào OU chứa **máy** mà lại cần áp **user settings**, phải bật **loopback processing** (Q127).

<!-- quiz -->
? Đăng xuất người dùng ngay khi họ ngắt kết nối. Dùng cài đặt nào?
+ Set time limit for disconnected sessions = Immediately
- Set time limit for active sessions = 1 phút
- Set time limit for active but idle sessions = 1 phút
= Cài đặt này nằm trong Session Time Limits. Đặt Immediately thì phiên bị ngắt sẽ đăng xuất luôn (Q93).
? Host join Entra Domain Services. Sửa GPO nào để áp dụng cho máy?
+ AADDC Computers
- Default Domain Policy
- Local Group Policy trên DC
= Entra DS có sẵn GPO AADDC Computers và AADDC Users (Q68, Q69).
<!-- /quiz -->

## 3. Chống rò rỉ dữ liệu

Có hai lớp: chặn dữ liệu đi ra qua đường kết nối, và chặn việc chụp lại màn hình.

| Tính năng | Cách bật |
|---|---|
| Chặn clipboard, ổ đĩa | RDP Properties hoặc Intune configuration profile (Q102, Q217) |
| **Screen capture protection** | Chính sách AVD (ADMX hoặc Intune) trên session host. Chặn phần mềm chụp màn hình trên client (Q86, Q104) |
| Client nào dùng được khi bật screen capture protection | Áp cho cả full desktop lẫn RemoteApp. Các bản client mới (Windows, macOS, web, iOS/Android) đều hỗ trợ nên vẫn kết nối được (Q159) |
| **Watermarking** (mã QR) | Chính sách AVD trên session host. Không chặn chụp nhưng in mã QR để truy vết ảnh bị lộ. Client không hỗ trợ (như mstsc) thì không có watermark (Q99, Q112) |

<!-- quiz -->
? Chặn chụp màn hình nội dung phiên trên máy người dùng. Dùng gì?
+ Screen capture protection (chính sách AVD trên session host)
- Watermarking trên client
- NSG
= Screen capture protection chặn ứng dụng chụp màn hình trên client. Watermark chỉ in mã QR để truy vết, không chặn (Q86, Q104).
<!-- /quiz -->

## 4. Kiểm soát ứng dụng và cấu hình máy

**Chặn chạy ứng dụng ngoài danh sách cho phép**: dùng **AppLocker** hoặc **WDAC** (Q71). Với WDAC, chính sách soạn ở dạng XML phải chuyển sang **binary** bằng `ConvertFrom-CIPolicy`, rồi copy vào `C:\Windows\System32\CodeIntegrity\CiPolicies\Active` (Q87).

**Cấu hình máy bằng Intune hay GPO:**
- Cấu hình (ví dụ Edge) cho máy hybrid join đã enroll Intune: dùng **Intune configuration profile**, hoặc **GPO on-prem** (Q138, Q139). **Compliance policy** chỉ đánh giá máy có đạt chuẩn không, không cấu hình được gì (Q140).
- GPO trong Entra DS không áp cho máy join AD on-prem (Q147).
- Muốn Intune quản lý cập nhật cho máy join AD: máy phải là **hybrid Entra joined** để tự enroll (Q151, Q208).
- Thêm người dùng vào nhóm Administrators cục bộ (personal pool): **GPO Preferences – Local Users and Groups** (Q76).

**Ở tầng Azure:** chỉ cho phép cài các VM extension đã duyệt bằng **Azure Policy** (Q225).

<!-- quiz -->
? Chặn người dùng chạy file .exe ngoài các app được phép. Dùng gì?
+ AppLocker hoặc WDAC
- RDP Properties
- Compliance policy của Intune
= AppLocker/WDAC kiểm soát file nào được chạy. RDP Properties và compliance policy không làm được việc này (Q71).
<!-- /quiz -->

## 5. Bảo vệ máy bằng Defender và Trusted launch

| Nhu cầu | Giải pháp |
|---|---|
| Antimalware cho VM | **Microsoft Antimalware extension** (Q65) |
| Defender for Endpoint cho VDI | Script onboarding cho VDI **chạy ở lần khởi động đầu** (startup script/GPO), **không** chạy trước Sysprep (Q98, Q116) |
| License Defender | Microsoft 365 E5 có Defender for Endpoint cho **Windows client**. Windows Server cần **Defender for Servers** (Q307) |
| JIT VM access | **Defender for Servers Plan 2**, cần NSG. Yêu cầu từ trang Connect, Defender for Cloud, hoặc Configuration của VM (Q85, Q89) |
| Kiểm tra trạng thái Defender Antivirus | `Get-MpComputerStatus` (Q270) |
| Secure Boot + vTPM | **Trusted launch** (VM Gen2) (Q220) |
| Mã hóa cả bộ nhớ khi xử lý dữ liệu nhạy cảm (PII) | **Confidential VM**. Chỉ chọn được lúc tạo VM, không chuyển VM có sẵn sang được (Q343) |
| Vị trí trong Windows Security | Controlled folder access nằm ở **Virus & threat protection**. Reputation-based protection nằm ở **App & browser control** (Q119) |

<!-- quiz -->
? Cần Secure Boot và vTPM cho session host. Chọn gì?
+ Trusted launch (VM Gen2)
- VM Gen1
- Azure Disk Encryption
= Trusted launch bật Secure Boot và vTPM, và chỉ có trên VM Gen2 (Q220).
<!-- /quiz -->

## 6. Đo hiệu năng hiển thị

Khi người dùng kêu phiên bị giật, cần biết thiếu tài nguyên ở **server, mạng hay client**. Performance Monitor có counter **RemoteFX Graphics(*)\Frames Skipped/Second**, với ba biến thể Insufficient Server Resources, Insufficient Network Resources và Insufficient Client Resources, chỉ ra đúng chỗ thiếu (Q38, Q233). Lấy session ID của người dùng trên host bằng `qwinsta` (Q193).

<!-- quiz -->
? Phiên bị giật. Counter nào cho biết thiếu tài nguyên ở server, mạng hay client?
+ `RemoteFX Graphics(*)\Frames Skipped/Second`
- `Processor(_Total)\% Processor Time`
- `Memory\Available MBytes`
= Counter này có ba biến thể: Insufficient Server, Network và Client Resources (Q38, Q233).
<!-- /quiz -->

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? Cần đặt scale factor 125% cho phiên remote. Sửa ở mục nào của host pool?
@ 57
+ RDP Properties
- Properties
- Overview (Registration key)
- Scaling plan
= `desktopscalefactor:i:125` nằm trong **RDP Properties**. Start VM on connect ở **Properties**; registration key ở **Overview**.
? Personal pool 15 VM join AD on-prem. Mỗi người đăng nhập phải tự vào nhóm Administrators cục bộ của VM mình. Cấu hình gì?
@ 76
+ Group Policy Preferences (Local Users and Groups)
- Role assignment Azure trên VM
- Device settings trong Azure AD
- Restricted Groups với nhóm Department1 cố định
= GPP thêm `%LogonDomain%\%LogonUser%` vào Administrators của chính máy đó. Device settings Azure AD chỉ cho máy Entra joined.
? Dùng mstsc.exe trên Device1 để vào Host1 (không có public IP) qua Bastion1. Bước đầu tiên?
@ 82
+ Nâng Bastion1 lên Standard SKU
- Gán public IP cho Host1
- Mở cổng 3389 trong NSG
= Native client cần Standard SKU, rồi bật **Native Client Support**, rồi chạy `az network bastion rdp`.
? Cần JIT VM access cho session host, chi phí thấp nhất. License nào?
@ 89
- Microsoft Defender for Servers Plan 1
+ Microsoft Defender for Servers Plan 2
- Microsoft 365 E5
- EMS E5
= JIT là tính năng của **Defender for Servers Plan 2**. Plan 1 không có.
? Đăng xuất người dùng khi họ ngắt kết nối. Giải pháp "Local Group Policy → Connections" có đạt không?
@ 94
- Có
+ Không
= Nhánh **Connections** chỉ điều khiển việc cho phép/số kết nối. Phải dùng **Session Time Limits**.
? Device1 (Windows 11) mở Host1 bằng Remote Desktop Connection (mstsc). Watermark có hiển thị không?
@ 112
- Có
+ Không
= Watermark cần client AVD có hỗ trợ (Windows App, web client, macOS, iOS, Android). mstsc không hỗ trợ.
? Onboard Defender for Endpoint cho VDI non-persistent. Cách nào sai?
@ 116
- Chạy script onboarding VDI ở lần khởi động đầu tiên
- Dùng GPO chạy script onboarding từ thư mục chia sẻ khi khởi động
+ Chạy onboarding trên VM gốc trước khi generalize image
= Onboard trước khi generalize khiến mọi VM trùng ID thiết bị.
? Session host chỉ có IP private. Admin cần RDP từ Azure portal. Dùng gì?
@ 130
+ Azure Bastion
- RD Connection Broker
- Application Gateway
- RD Session Host
= Bastion kết nối qua HTTPS 443 từ portal tới VM IP private.
? Admin phải vào host IP private bằng Azure CLI và Remote Desktop client cho Windows. Cần gì?
@ 169
+ Azure Bastion Standard SKU (native client)
- Azure Bastion Basic SKU
- Azure Front Door
- Application Gateway
= Native client (`az network bastion rdp`) cần Standard trở lên.
? Desktop personal hybrid joined, đã enroll Intune. Cấu hình bảo mật Edge bằng "compliance policy" có đạt không?
@ 140
- Có
+ Không, phải dùng configuration profile
= Compliance policy chỉ **đánh giá** thiết bị; configuration profile mới **đặt** cài đặt.
? Session host join AD on-prem, muốn dùng Microsoft Endpoint Manager quản lý update bảo mật. Làm gì?
@ 208
+ Hybrid Microsoft Entra join rồi enroll Intune
- Đổi host pool sang Pooled
- Đổi load balancing sang Depth-first
- Tạo lại VM từ image Windows 10 multi-session
= Intune chỉ quản lý máy đã **enroll**; máy AD on-prem cần hybrid join trước.
? Troubleshoot chất lượng khung hình kém trong một phiên đang chạy. Dùng nhóm counter nào?
@ 233
+ RemoteFX Graphics
- Terminal Services
- GPU Engine
- Network Interface
= Frame Quality, Frames Skipped/Second… nằm trong **RemoteFX Graphics**.
? Kiểm tra trạng thái Microsoft Defender Antivirus trên Host1. Chạy cmdlet nào?
@ 270
- Get-DscConfigurationStatus
+ Get-MpComputerStatus
- Get-KdsConfiguration
- Get-BCStatus
= Module Defender: `Get-MpComputerStatus` cho biết real-time protection, phiên bản signature…
? Bật screen capture protection trên 10 session host, ít công nhất. Đáp án của đề là gì?
@ 104
- Sửa RDP Properties của host pool
+ Thêm extension (ví dụ Custom Script Extension) cho từng session host
- Đăng nhập từng máy sửa Local Group Policy
= RDP Properties không có cài đặt này; đặt khóa `fEnableScreenCaptureProtect` hàng loạt qua extension (hoặc GPO/Intune).
? VM1 là session host thường. App1 xử lý dữ liệu PII và phải chạy trên **confidential VM**. Làm gì?
@ 343
- Bật File Integrity Monitoring trên VM1
- Bật Azure Disk Encryption cho VM1
+ Tạo VM mới rồi cài App1
= Không chuyển được VM thường thành confidential VM, phải tạo mới ngay từ đầu.
<!-- /quiz -->
