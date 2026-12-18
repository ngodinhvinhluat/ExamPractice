# Lời giải Q81–Q120

X(81, """- **Managed identity** là thuộc tính của **máy ảo** (hoặc tài nguyên Azure khác), không phải của RemoteApp. Muốn App1 dùng managed identity (ví dụ truy cập Key Vault/Storage), bật managed identity trên các VM nơi App1 chạy: **Host1 và Host2**.
- **Clipboard redirection** là thuộc tính RDP, cấu hình trong **RDP Properties của host pool Pool1**. Nó áp dụng cho mọi app/desktop của pool.

Application group (AG1) và workspace (WS1) không có các cài đặt này.""", ["rdp", "terms"])

X(82, """Host1 không có public IP, nên kết nối bằng **mstsc.exe** trên máy cục bộ phải đi qua **Azure Bastion native client**:

1. **Nâng Bastion1 lên Standard SKU**, vì Basic không hỗ trợ native client.
2. **Bật Native Client Support** trong cấu hình Bastion1.
3. Trên Device1, chạy **`az network bastion rdp --name Bastion1 --resource-group ... --target-resource-id <Host1>`**. Lệnh này mở mstsc qua tunnel của Bastion.

Không cần gán public IP hay mở cổng 3389.""", ["security"])

X(83, """Script tạo danh sách loại trừ Defender theo khuyến nghị FSLogix:
- Các driver FSLogix.
- File `*.VHD/*.VHDX` trong `%TEMP%` và `%Windir%\\TEMP`.
- File trên share của **storageacct1 và storageacct2**. Với `$cloudcache = $true`, cả hai vị trí Cloud Cache đều được thêm.

Thư mục Teams được loại trừ gồm `*.txt` trong `%appdata%\\Microsoft\\Teams`, thư mục **Media-stack** và **meeting-addin\\Cache**. Vì vậy loại trừ áp dụng cho **Media-stack, Cache và mọi file text**.""", ["fscloudcache", "fslogix"])

X(84, """Hai app khác nhau trong Conditional Access:

- **Azure Virtual Desktop** (app ID 9cdead84-a844-4324-93f2-b2e6bb768d07): client xác thực khi **subscribe feed** và lấy token kết nối.
- **Microsoft Remote Desktop** (a4a365df-50f1-4397-bc59-1a1564b8bb9c): dùng khi **xác thực vào session host bằng SSO** (Microsoft Entra authentication cho RDP). Tên mới của app này là *Windows Cloud Login*.""", ["ca", "sso"])

X(85, """Khi JIT đã bật cho VM, có thể gửi yêu cầu truy cập từ:

- trang **Connect** của VM (nút *Request access*);
- **Microsoft Defender for Cloud** → Workload protections → Just-in-time VM access;
- mục **Configuration** của VM (Just-in-time VM access).

Các mục như Networking hay Run command không dùng để yêu cầu JIT.""", ["defender"])

X(86, """**Screen capture protection** được bật bằng **chính sách trên session host**: Administrative Template của AVD (`terminalserver-avd.admx`) → *Enable screen capture protection*, triển khai bằng **Group Policy** hoặc Intune.

- RDP Properties (clipboard, video encoding) không bật được tính năng này.
- Không có VM extension cho screen capture protection.""", ["screencap"])

X(87, """Policy WDAC được viết ở dạng XML, nhưng Windows chỉ áp dụng dạng **nhị phân**:

1. **Chuyển Policy1.xml sang binary** (`ConvertFrom-CIPolicy` → file `{PolicyID}.cip`).
2. **Copy vào `C:\\Windows\\System32\\CodeIntegrity\\CiPolicies\\Active`** (cho multiple policy format), rồi khởi động lại hoặc refresh policy.

Có thể triển khai hàng loạt bằng Intune/GPO/script.""", ["wdac"])

X(88, """Cài đặt FSLogix **theo từng người dùng/nhóm** nằm dưới `HKLM\\SOFTWARE\\FSLogix\\Profiles\\ObjectSpecific\\<SID>`, và tên khóa phải là **SID** của user/group. FSLogix không nhận UPN hay DOMAIN\\user ở đây.

Vì vậy tham chiếu User1 bằng **S-1-5-21-4534338-1127018997-2609994386-5108**.""", ["fsreg"], warn="File gốc chọn B (CONTOSO\\User1). Theo tài liệu FSLogix (ObjectSpecific), cấu hình per-user dùng SID, nên web chấm theo D.", ans=["D"])

X(89, """**Just-in-time VM access** là tính năng của **Microsoft Defender for Servers Plan 2** (Defender for Cloud). Plan 1 không có JIT.

EMS E5 và Microsoft 365 E5 không bao gồm Defender for Servers cho VM Azure. Vì vậy rẻ nhất là **Defender for Servers Plan 2**.""", ["defender"])

X(90, """Cài đặt FSLogix per-user (ObjectSpecific) dùng **SID trong AD**, nên user phải có danh tính AD DS:

- **Host1** (Pool1, Microsoft Entra joined) + **User1** (Entra, *được sync từ on-prem*, nên có SID AD) → **Yes**. Profile trên Entra-joined host cần danh tính hybrid (Azure Files + Entra Kerberos).
- Host1 + **User2** (Entra **cloud-only**, không có SID AD) → **No**.
- **Host2** (AD DS joined) + **User3** (user AD DS) → **Yes**.""", ["fsreg", "fileskerb"])

X(91, """**Không đạt.** Nhánh *Security Settings* (account policies, local policies, audit…) không có cài đặt đăng xuất khi phiên bị ngắt kết nối.

Cài đặt đúng nằm ở *Administrative Templates → Windows Components → Remote Desktop Services → Remote Desktop Session Host → **Session Time Limits***.""", ["rdp"])

X(92, """**Không đạt.** *Remote Session Environment* chứa cài đặt về hiển thị, độ sâu màu, RemoteFX, wallpaper… Không có giới hạn thời gian cho phiên ngắt kết nối.

Dùng **Session Time Limits** → *Set time limit for disconnected sessions*.""", ["rdp"])

X(93, """**Đạt.** Trong **Session Time Limits**, bật *Set time limit for disconnected sessions* với giá trị nhỏ nhất (**Immediately**/1 phút): phiên bị ngắt kết nối sẽ bị **đăng xuất** ngay.

Đặt qua Local Group Policy trên session host (hoặc GPO domain/Intune để triển khai hàng loạt).""", ["rdp"])

X(94, """**Không đạt.** Nhánh *Connections* điều khiển việc cho phép kết nối, số kết nối tối đa, reconnect… Không có cài đặt đăng xuất khi ngắt kết nối.

Cần dùng **Session Time Limits**.""", ["rdp"])

X(95, """Case Litware yêu cầu xác thực lại theo chu kỳ khi dùng AVD:

- **Target resources**: **Azure Virtual Desktop**.
- **Session controls**: **Sign-in frequency**.

Đây là cùng ý với Q24; giao diện mới đổi "Cloud apps" thành "Target resources".""", ["ca", "califetime"])

X(96, """Yêu cầu **xác thực lại mỗi 6 giờ** = *Sign-in frequency*, là một session control của **Conditional Access**. Vì vậy bước đầu tiên là **tạo Conditional Access policy**.

Tenant mới có Security defaults bật sẵn, và Security defaults phải tắt trước khi bật policy CA. Nhưng câu hỏi đề "first" theo đáp án mẫu là tạo policy (portal cũng nhắc tắt Security defaults khi bật policy).

Authentication methods policy và MFA không đặt được thời gian phiên.""", ["califetime", "ca"])

X(97, """CAPolicy1 **chỉ áp dụng cho Group1**, bắt MFA. Authenticator: Group1 dùng chế độ **Push** (có **number matching**, nay bắt buộc cho mọi push), Group2 dùng **Passwordless**.

- **User1** (Group1): bị bắt MFA, xác nhận push bằng number matching → **Yes**.
- **User2** (chỉ Group2): không nằm trong CAPolicy1 nên không bị hỏi MFA, đăng nhập không qua bước number matching → **No**.
- **User3** (Group1 + Group2): thuộc phạm vi policy và Authenticator → **Yes**.""", ["mfa", "cagrant"])

X(98, """Với VDI (đặc biệt là image dùng chung), Microsoft hướng dẫn **không** chạy onboarding Defender for Endpoint trên image gốc trước sysprep. Nếu làm vậy, mọi VM sẽ trùng *SenseId* và bị nhận là cùng một thiết bị.

Cách đúng: **đưa script onboarding VDI vào image** (ví dụ `C:\\Windows\\System32\\GroupPolicy\\Machine\\Scripts\\Startup`) và **chạy khi khởi động lần đầu** (startup script/GPO). Mỗi session host sẽ onboard với danh tính riêng.

MSIX và automation task không liên quan.""", ["security", "defender"])

X(99, """Watermarking (dấu QR) chỉ được áp dụng khi kết nối qua **dịch vụ AVD** bằng client có hỗ trợ: Windows App/Remote Desktop client, web client, iOS, macOS… Client không hỗ trợ sẽ bị từ chối kết nối qua AVD.

- **Host1** có public IP: ngoài AVD, người dùng còn RDP trực tiếp được, kể cả User3 dùng mstsc.
- **Host2** không có public IP: chỉ vào được qua AVD.

Đáp án theo file gốc: Host1: User1–User4, Host2: User3. Lưu ý lý luận chính thức: mstsc (Remote Desktop Connection) không hỗ trợ watermark khi đi qua AVD.""", ["watermark", "clients"], warn="Đáp án gốc cho Host2 (\"User3 only\") khó khớp với tài liệu. Theo Microsoft Learn, mstsc không hỗ trợ watermarking, còn Edge, Remote Desktop client và iOS thì có. Nên đọc kỹ tài liệu watermarking.")

X(100, """**Number matching** là tính năng của **Microsoft Authenticator** (push notification). Nó được cấu hình trong **Microsoft Entra admin center** → Protection → Authentication methods → Microsoft Authenticator. Hiện tại number matching đã bật mặc định cho mọi push.

SMS/OATH không có number matching. Intune hay host pool không chứa cài đặt này.""", ["mfa"])

X(101, """Yêu cầu: khi người dùng dùng **trình duyệt web** (web client), phải dùng Authenticator (MFA):

- **Target resources → Cloud apps**: Azure Virtual Desktop.
- **Conditions → Client apps**: chọn *Browser*.
- **Grant → Require multifactor authentication**.

Device platforms hay Locations không phân biệt được trình duyệt và app.""", ["ca", "cadevice"])

X(102, """- **Chặn clipboard từ session host ra máy cục bộ**: session host đã enroll Intune, nên dùng **Intune configuration profile** (Settings catalog → AVD/RDS *Restrict clipboard transfer from server to client*) là ít công nhất.
- **Chặn web nguy hiểm theo Defender TI**: dùng **Defender for Endpoint**: *Network protection* / *Web content filtering*, custom indicators. Dữ liệu Threat Intelligence đến từ Defender.

Conditional Access không chặn được clipboard hay website.""", ["intunecfg", "defender"])

X(103, """Session host **join AD DS (contoso.com)**, nên người dùng phải có **tài khoản AD DS được sync lên Microsoft Entra ID (hybrid identity)** mới đăng nhập Windows được:

- User1 (sync từ contoso.com): đăng nhập được.
- User2 (cloud-only): không có tài khoản trong AD, nên không đăng nhập vào VM AD-joined được dù đã được gán app group.
- User3 (guest fabrikam): không có tài khoản AD.

→ **User1 only.**""", ["prereq", "entrajoin"], warn="File gốc chọn B (User1 và User2). Theo Microsoft Learn, session host AD DS-joined yêu cầu danh tính hybrid, tài khoản cloud-only không đăng nhập được. Web chấm theo A.", ans=["A"])

X(104, """Screen capture protection được bật bằng chính sách AVD trên session host (GPO/Intune, khóa registry `fEnableScreenCaptureProtect`). RDP Properties (Session behavior/Display) không có cài đặt này.

Đáp án của file gốc là **thêm extension cho từng session host**, ví dụ Custom Script Extension đặt registry hàng loạt, ít công hơn đăng nhập từng máy sửa local policy.""", ["screencap"], warn="Microsoft Learn chỉ mô tả bật screen capture protection bằng Group Policy hoặc Intune, không có extension riêng. Đáp án C là của file gốc. Nếu đề thi có lựa chọn GPO domain/Intune thì nên chọn lựa chọn đó.")

X(105, """**Azure Bastion** cho phép quản trị viên RDP/SSH vào VM **ngay trong Azure portal** qua TLS 443, VM không cần public IP và không mở cổng 3389 ra Internet.

- Azure Firewall và Defender for Cloud không cung cấp kết nối qua portal.
- Conditional Access chỉ kiểm soát đăng nhập.""", ["security"])

X(106, """Cả hai GPO đặt *Set time limit for active Remote Desktop Services sessions* ở cả nhánh Computer và User. Với các policy Remote Desktop Services, **cấu hình Computer Configuration được ưu tiên** hơn User Configuration khi trùng.

Hai GPO AADDC Computers và AADDC Users đều có nhánh Computer, nhưng **AADDC Computers** mới áp dụng cho đối tượng máy (session host nằm trong OU AADDC Computers). Giới hạn có hiệu lực là **2 giờ** (Computer config của AADDC Computers).

Nhánh Computer của GPO AADDC Users (8 giờ) không áp dụng vì GPO đó chỉ link tới OU chứa user.""", ["aaddsadmin"])

X(107, """Cần **cả hai** điều kiện:
1. Được gán **AppGrp1** (Desktop của Pool1): **Group2 và User3**.
2. Được gán gói app attach **XML Notepad**: **Group1 và User3**.

- **User1** (Group1): có app attach nhưng **không** được gán desktop → **No**.
- **User2** (Group2, mà Group2 là thành viên của Group1): có desktop qua Group2 và app attach qua nhóm lồng Group1 → **Yes**.
- **User3**: được gán trực tiếp cả hai → **Yes**.""", ["msix", "appgroups"])

X(108, """Giới hạn **vị trí** người dùng truy cập dịch vụ (Seattle, Vancouver) → **Conditional Access** với **Named locations** (dải IP public của hai văn phòng): Block mọi location trừ hai named location này.

- NSG/Azure Firewall không áp dụng được, vì lưu lượng tới AVD đi qua gateway của Microsoft chứ không vào thẳng VNet.
- RDP Shortpath chỉ tối ưu đường truyền.""", ["ca", "cadevice"])

X(109, """Trên cả hai host: *FSLogix Profile Include list* = Group1 (User1, User2); *Exclude list* = Group2, mà Group2 chứa Group3 (User1, User2). Với FSLogix, **Exclude thắng Include**, nên User1 bị loại khỏi profile container và mỗi lần nhận profile cục bộ mới.

Để chỉ sửa cho User1 (ít ảnh hưởng nhất): **gỡ User1 khỏi Group3**.

- D (gỡ Group3 khỏi Group2) làm thay đổi cả User2.
- A không có tác dụng vì exclude vẫn thắng.
- B ảnh hưởng mọi thành viên.""", ["fsexclude", "fsreg"])

X(110, """Cả hai yêu cầu đều là **Grant controls** của Conditional Access: chọn *Require multifactor authentication* **và** *Require device to be marked as compliant*, với tùy chọn *Require all the selected controls*.

Session controls dùng cho sign-in frequency, app enforced restrictions…""", ["cagrant", "ca"])

X(111, """- **Pool1** (session host join **AD DS**): chỉ danh tính **hybrid** (đồng bộ từ AD) mới có tài khoản trong AD để đăng nhập Windows → **User2**.
- **Pool2** (Microsoft Entra joined): đăng nhập bằng danh tính Microsoft Entra, nên user member đăng nhập được, cả cloud-only (User1) lẫn hybrid (User2). Microsoft hiện cũng hỗ trợ **external identity (guest)** trên session host Microsoft Entra joined, nên **User3** (guest) cũng đăng nhập được → **User1, User2 và User3**.

Khi đi thi, chọn đáp án này. Một số tài liệu cũ ghi guest không vào được session host Entra joined; điều đó chỉ đúng trước khi Microsoft hỗ trợ external identity.""", ["entrajoin", "extid", "prereq"], warn="Đáp án theo Microsoft Learn hiện tại: session host Microsoft Entra joined hỗ trợ tài khoản guest (external identity), nên Pool2 gồm cả User3. Lựa chọn \"User1 and User2 only\" là theo tài liệu cũ, không nên chọn.")

X(112, """Watermarking được hỗ trợ trên **Windows App/Remote Desktop client cho Windows, macOS, iOS/iPadOS, Android và web client**.

- Device1 (Windows 11) + **web browser** → Host1: có watermark → **Yes**.
- Device2 (macOS) + **web browser** → Host2: có watermark → **Yes**.
- Device1 + **Remote Desktop Connection (mstsc)**: mstsc không hỗ trợ watermark (và không kết nối được qua AVD broker) → **No**.""", ["watermark"])

X(113, """**Microsoft Entra Kerberos** cho Azure Files (khi ra đề) chỉ hỗ trợ **hybrid user identity**: user tạo trong AD DS và **sync** lên Entra ID, vì quyền NTFS dựa trên SID AD.

- User1: chưa sync, không có danh tính Entra → không dùng được.
- **User2**: hybrid (sync Enabled) → dùng được.
- User3: cloud-only → không dùng được.

→ **User2 only.**""", ["fileskerb", "storefs"], warn="File gốc chọn D (User2 và User3). Theo Microsoft Learn (phiên bản dùng cho đề), Entra Kerberos chỉ hỗ trợ danh tính hybrid. Hỗ trợ cloud-only mới ở dạng preview. Web chấm theo B.", ans=["B"])

X(114, """Để gán quyền share-level cho tài khoản Microsoft Entra trên Azure Files khi session host join Azure AD DS:

1. **Tạo storage account Premium file shares** (FileStorage), vì FSLogix cần SMB share.
2. Trong *Data storage → File shares → Identity-based access*, **bật identity source = Microsoft Entra Domain Services**. Sau đó mới gán role *Storage File Data SMB Share…* cho user/group Entra.

"Default to Microsoft Entra authorization in the Azure portal" chỉ ảnh hưởng cách **portal** duyệt dữ liệu. Block blob hay ổ đĩa ảo không phải SMB share.""", ["filesaadds", "files"], warn="File gốc chọn A và C. Tùy chọn C chỉ ảnh hưởng cách portal truy cập dữ liệu, còn tạo tài khoản Premium file shares (D) là bắt buộc. Web chấm theo A và D.", ans=["A", "D"])

X(115, """Bắt buộc **passwordless** = Conditional Access policy với Grant *Require authentication strength* = *Passwordless MFA*:

- **Policies**: tạo policy Conditional Access cho AVD.
- **Manage → Authentication strengths**: định nghĩa/chọn strength *Passwordless MFA* (Windows Hello, FIDO2, Authenticator phone sign-in).

Named locations, Terms of use… không ép phương thức xác thực.""", ["cagrant", "mfa"])

X(116, """Onboard Defender for Endpoint cho VDI có hai cách đúng:

- **A**: đặt script onboarding VDI trong image (VM1) và chạy ở **lần khởi động đầu tiên** (startup script).
- **B**: dùng **GPO** chạy script onboarding từ **thư mục chia sẻ** khi máy khởi động.

D (chạy onboarding trước khi generalize) làm mọi VM trùng ID thiết bị. App attach không liên quan.""", ["defender", "security"])

X(117, """Case Northwind yêu cầu phương thức xác thực mạnh khi người dùng truy cập qua client nhất định:

- **Target resources**: **Resources (formerly cloud apps)**, chọn Azure Virtual Desktop.
- **Conditions**: **Client apps** (ví dụ Browser).
- **Grant**: **Require authentication strength** (ví dụ phishing-resistant/passwordless).

*Require MFA* đơn thuần không ép được phương thức cụ thể.""", ["cagrant", "ca"])

X(118, """Certificate-based authentication (CBA) chỉ **bật cho Group1**:

- **User1** (Group1): dùng chứng chỉ AdatumCA để xác thực, **không cần mật khẩu** → **Yes**.
- **User2** (chỉ Group2): không trong phạm vi CBA, nên không xác thực bằng chứng chỉ được → **No**.
- **User3** (Group1 + Group2): thuộc CAPolicy1 (bắt MFA cho AVD). Theo đáp án gốc, User3 phải dùng chứng chỉ → **Yes**. CBA (cấu hình multifactor) đáp ứng yêu cầu MFA.""", ["mfa", "cagrant"])

X(119, """Trong ứng dụng Windows Security:

- **Controlled folder access** (chống ransomware) nằm ở **Virus & threat protection** → Ransomware protection.
- **Reputation-based protection** (SmartScreen, chặn ứng dụng không mong muốn) nằm ở **App & browser control**.

Có thể triển khai hàng loạt qua Intune/GPO cho 20 session host.""", ["security"])

X(120, """Một storage account chỉ được **đăng ký với một Recovery Services vault** cho Azure Files backup. Muốn chuyển share1 sang Vault2:

1. **Stop backup** cho share1 trên Vault1 (giữ hoặc xóa dữ liệu backup).
2. **Unregister storage1** khỏi Vault1.
3. **Cấu hình backup share1 vào Vault2.**""", ["backup"])
