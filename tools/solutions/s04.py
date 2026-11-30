# Lời giải Q121–Q165

X(121, """Tên hiển thị của RemoteApp trong client là thuộc tính **FriendlyName** của **application** (đối tượng `Microsoft.DesktopVirtualization/applicationGroups/applications`). Lệnh sửa:

`Update-AzWvdApplication -ResourceGroupName RG -GroupName <AppGroup> -Name AppVersion1 -FriendlyName "Sales Contact Application"`

- Update-AzWvdApplicationGroup đổi thuộc tính của cả app group.
- Register-AzWvdApplicationGroup gắn app group vào workspace.
- New-AzADApplication tạo app registration Entra.""", ["publishapps"])

X(122, """Chặn copy/paste giữa RemoteApp và máy cục bộ = tắt **clipboard redirection** trong **RDP Properties của Pool1** (Device redirection → Clipboard = *Clipboard on local computer isn't available in remote session*, tức `redirectclipboard:i:0`).

- AppLocker kiểm soát việc chạy ứng dụng.
- Lock chỉ chống xóa/sửa tài nguyên Azure.
- Reader role không liên quan.""", ["rdp"])

X(123, """Người dùng chỉ thấy app trong client khi app group **vừa được gán cho họ vừa được đăng ký vào một workspace**.

- AppGroup1 (Word, Group1) nằm trong Workspace1.
- AppGroup2 (Excel, Group2) nằm trong Workspace2.
- **AppGroup3 (PowerPoint) không thuộc workspace nào**, nên không ai thấy PowerPoint.

Với User1 (Group1): PowerPoint **No**, Word **Yes**. User2: PowerPoint **No**.""", ["appgroups", "terms"])

X(124, """Teams trên AVD chỉ có gọi/họp tối ưu (media optimization) khi có:
- registry `IsWVDEnvironment = 1`;
- **Remote Desktop WebRTC Redirector Service** trên session host (với Teams mới: SlimCore/plugin);
- Teams bản dành cho VDI.

Thiếu WebRTC Redirector Service thì Teams báo không hỗ trợ gọi/họp. Vì vậy cần **cài WebRTC Redirector Service**.

Remote audio mode, add-in Outlook và audio input redirection không bật được tính năng này.""", ["teams"])

X(125, """FSLogix Application Masking áp dụng **trên máy chạy ứng dụng**, tức session host. File rule (`.fxr`) và assignment (`.fxa`) phải được copy vào **`C:\\Program Files\\FSLogix\\Apps\\Rules`** trên **mọi session host**. FSLogix sẽ tự áp dụng ngay.

Máy client Windows 10 của người dùng hay profile container không phải nơi đặt rule.""", ["fsapprule"])

X(126, """Client Remote Desktop (MSRDC) cho Windows có lệnh **`msrdcw.exe /reset [/f]`**. Lệnh này xóa cấu hình, **gỡ subscribe mọi workspace** và đưa client về mặc định.

- `mstsc` là Remote Desktop Connection cũ.
- `resetengine` và `resetpluginhost` không phải lệnh của client.""", ["remoteapptrouble", "clients"])

X(127, """GPO chỉ chứa **User Configuration** nhưng được link vào OU chứa **computer** (WVDHostsOU). Mặc định, phần user của GPO chỉ áp dụng cho user nằm trong OU được link, mà user lại ở CorpUsers.

Bật **Group Policy loopback processing** (Merge hoặc Replace) trong một GPO áp dụng cho session host. Khi đó user settings của GPO link vào OU máy sẽ áp dụng cho mọi người đăng nhập vào các máy đó. Đây là cấu hình chuẩn cho RDS/AVD.""", ["optimize"])

X(128, """Người dùng **không cài được ứng dụng**, nên dùng **web client** của AVD qua trình duyệt HTML5 như **Microsoft Edge**. Edge có sẵn trên Windows 10, và người dùng truy cập `https://windows.cloud.microsoft` (trước là `https://client.wvd.microsoft.com/arm/webclient`).

- RemoteApp and Desktop Connection (RADC) và Remote Desktop Connection (mstsc) không hỗ trợ AVD (ARM).
- Remote Desktop Manager là phần mềm bên thứ ba phải cài.""", ["webclient"])

X(129, """Quyền **mở phiên AVD** được cấp bằng cách **gán user/group vào application group** (role Desktop Virtualization User trên app group). Chỉ những ai được gán mới thấy và kết nối được desktop/app.

- Role scoped vào host pool hay session host là role quản trị, không cấp quyền kết nối.
- Thêm vào nhóm local Remote Desktop Users là việc AVD tự xử lý và không giới hạn được ai thấy tài nguyên.""", ["appgroups", "rbac"])

X(130, """Session host chỉ có IP private. Quản trị viên RDP **từ Azure portal** → dùng **Azure Bastion**: dịch vụ PaaS trong VNet, kết nối qua HTTPS 443 tới portal.

RD Connection Broker và RD Session Host là role của RDS truyền thống. Application Gateway là cân bằng tải web.""", ["security"])

X(131, """Mỗi tháng tên file .exe thay đổi, nên RemoteApp cũ trỏ sai đường dẫn. Thuộc tính `FilePath` của application không được thay đổi sau khi tạo. Tự động hóa bằng cách:

1. **Remove-AzWvdApplication**: xóa RemoteApp cũ.
2. **New-AzWvdApplication**: tạo lại RemoteApp **cùng tên/FriendlyName/icon** nhưng `-FilePath` mới.

Người dùng vẫn thấy cùng tên ứng dụng. Không cần tạo app group mới hay gán quyền lại. Lệnh MSIX không liên quan vì đây là MSI.""", ["publishapps"])

X(132, """**MSIX app attach** cho phép chạy ứng dụng **đóng gói container hóa (MSIX)** từ image VHD(X)/CIM được mount động vào session host khi người dùng đăng nhập, **không cài** ứng dụng vào OS.

EXE/MSI là bộ cài truyền thống. APPX là định dạng cũ và không dùng cho app attach.""", ["msix"])

X(133, """- **storage1**: dùng **private endpoint**. Session host truy cập Azure Files qua IP private trong VNet, đi trên backbone Microsoft, không qua endpoint public. Đây là cấu hình khuyến nghị cho FSLogix.
- **Session host**: mạng đã dùng tới 95%. Băng thông mạng của Azure VM được giới hạn **theo kích thước VM**, không theo số NIC. Vì vậy cần **tăng kích thước VM** để có thêm băng thông.

Write Accelerator chỉ dùng cho ổ M-series.""", ["filespe", "sizes"], warn="File gốc chọn \"Add additional network adapters\" cho session host. Theo Microsoft Learn, băng thông VM phụ thuộc vào kích thước VM, thêm NIC không tăng băng thông. Web chấm theo \"Increase the virtual machine size\".")

X(134, """FSLogix Application Masking: sau khi tạo rule (`.fxr`) và assignment (`.fxa`) bằng Rule Editor trên máy quản trị, chỉ cần **copy các file vào `C:\\Program Files\\FSLogix\\Apps\\Rules` trên các session host**. FSLogix đọc và áp dụng ngay, không cần biên dịch.

Session host đã dùng FSLogix profile nên đã có agent. Registration token không liên quan.""", ["fsapprule"])

X(135, """Giới hạn thời lượng phiên (*Set time limit for active Remote Desktop Services sessions* = 3 giờ) là **Group Policy** trên session host. Session host join contoso.com, nên dùng **GPO trong contoso.com** link vào OU chứa session host.

RDP Properties của host pool, workspace và JIT không có cài đặt này.""", ["rdp"])

X(136, """Chuẩn bị MSIX app attach:

1. **Tạo chứng chỉ ký (signing certificate)**: MSIX bắt buộc được ký, và session host phải tin chứng chỉ này.
2. **Tạo MSIX package** (MSIX Packaging Tool) và ký bằng chứng chỉ.
3. **Tạo MSIX image**: giải nén gói vào VHD/VHDX/CIM bằng `msixmgr`.
4. **Upload image lên Share1** (Azure Files) để host pool mount.

Sau đó mới thêm package vào host pool và publish.""", ["msixappattach", "msix"])

X(137, """Domain contoso.com sync lên Entra ID, và session host (theo đề) dùng AD DS:

- **storage1**: **join vào domain contoso.com** (bật AD DS authentication, tạo computer/service account cho storage account bằng `AzFilesHybrid`/`Join-AzStorageAccount`).
- **Group1**: role share-level tối thiểu để đọc/ghi profile là **Storage File Data SMB Share Contributor**. Elevated Contributor thêm quyền sửa ACL, không cần cho người dùng.""", ["filesad", "filesrbac", "fsfiles"])

X(138, """Desktop là **hybrid joined** vào AD on-premises, nên vẫn nhận **GPO từ domain on-prem**. Microsoft cung cấp ADMX cho Edge để cấu hình bảo mật trình duyệt qua Group Policy.

Theo kỹ thuật, tạo GPO trong domain on-premises **đáp ứng** yêu cầu, cũng như Intune configuration profile (Q139).""", ["intunecfg"], warn="File gốc chọn No. Nhưng máy hybrid join vào domain on-prem nhận được GPO, và Microsoft có template ADMX cho Edge, nên giải pháp này đạt. Web chấm là Yes.", ans=["Yes"])

X(139, """**Đạt.** Máy đã enroll Intune, nên tạo **configuration profile** (Settings catalog → Microsoft Edge, hoặc Security baseline for Edge) là cách triển khai thiết lập bảo mật Edge.""", ["intunecfg"])

X(140, """**Không đạt.** **Compliance policy** chỉ **đánh giá** thiết bị có đạt chuẩn hay không (dùng cho Conditional Access). Nó **không cấu hình** thiết lập Edge.

Phải dùng **configuration profile** (hoặc GPO).""", ["intunecfg"])

X(141, """Đăng xuất người dùng khỏi session host dùng cmdlet AVD `Get-AzWvdUserSession` + **`Remove-AzWvdUserSession`** (và có thể `Update-AzWvdSessionHost -AllowNewSession:$false` để bật drain mode). Các cmdlet này thuộc module **Az.DesktopVirtualization**.

Az.Compute quản lý VM, Az.Automation quản lý runbook, Az.Maintenance quản lý maintenance configuration.""", ["drain"])

X(142, """Chỉ cho phép người dùng **từ mạng on-premises** truy cập AVD → **Conditional Access** với **named location** là IP public của văn phòng, block các location khác. Đây là cách ít công nhất.

Lưu lượng client tới AVD đi qua Internet tới gateway của Microsoft, không qua VPN hay firewall trong VNet. Vì vậy Azure Firewall, NSG và UDR không lọc được.""", ["ca", "netconn"])

X(143, """Teams (bản classic) tối ưu media trên AVD cần 3 thứ **trên session host (VM)**:

- **C**: registry `HKLM\\SOFTWARE\\Microsoft\\Teams\\IsWVDEnvironment = 1`.
- **E**: **Remote Desktop WebRTC Redirector Service** (tên cũ: Teams WebSocket Service).
- **F**: **Teams desktop app** (cài per-machine).

Trên máy Windows 10 của người dùng chỉ cần Remote Desktop client bản mới, không cài Teams hay WebSocket ở đó.""", ["teams"])

X(144, """FSLogix **Cloud Cache** dùng registry **`CCDLocations`** thay cho `VHDLocations`. Hai giá trị **không được cùng tồn tại**: nếu có cả hai, FSLogix dùng VHDLocations. Vì vậy khi chuyển sang Cloud Cache phải **xóa VHDLocations** và thêm `CCDLocations`.

Gỡ agent hay Office Container không liên quan.""", ["fscloudcache", "fsreg"])

X(145, """FSLogix tạo các **nhóm local** trên mỗi session host: *FSLogix Profile Include List* (mặc định Everyone) và **FSLogix Profile Exclude List**. Thêm user/nhóm vào **Exclude List** (hoặc chỉnh Include List) thì họ không dùng profile container. Có thể đặt hàng loạt bằng GPO Restricted Groups/Intune.

Application Masking, AppLocker và RDP Properties không điều khiển việc dùng profile container.""", ["fsexclude"])

X(146, """Thứ tự đánh giá assignment của Application Masking: **user** được ưu tiên hơn **group**. Trong các group, rule *Applies = Yes* của group cụ thể thắng *Everyone*.

Rule ẩn `C:\\Folder1`. Assignment:
- Everyone: Yes
- Group1: **No**
- Group3: Yes
- User2: **No**

Kết quả:
- **User1** (Group1): Group1 = No → rule không áp dụng → thấy Folder1 → **Yes**.
- **User2**: assignment cấp user = No → **Yes**.
- **User3** (Group1 + Group3): Group3 = Yes nên rule áp dụng, Folder1 bị ẩn → **No**.""", ["fsapprule"])

X(147, """**Không đạt.** Desktop **join vào domain AD on-premises**, không join vào managed domain Azure AD DS. GPO trong Azure AD DS chỉ áp dụng cho máy join Azure AD DS, nên không tác động tới các desktop này.""", ["aaddsadmin"])

X(148, """Web client AVD hỗ trợ trình duyệt HTML5 hiện đại (**Edge, Chrome, Firefox, Safari**) trên **Windows, macOS, Linux, ChromeOS**. Nó **không hỗ trợ Internet Explorer** và không hỗ trợ trình duyệt trên **iOS/Android** (thiết bị di động dùng app).

- User1 (macOS + Firefox): được.
- User2 (IE): không.
- User3 (iOS Safari): không.

→ **User1 only.**""", ["webclient"])

X(149, """MSI của Remote Desktop client cho Windows mặc định cài **per-user**. Muốn **mọi người** đăng nhập máy đều dùng được, cài **per-machine** bằng:

`msiexec /i RemoteDesktop.msi /qn ALLUSERS=1`

ALLUSERS=2 cùng MSIINSTALLPERUSER=1 sẽ là cài per-user.""", ["clients"])

X(150, """Yêu cầu: hiệu năng đọc/ghi **cao nhất** và xác thực SMB bằng user/group của **contoso.com** (AD DS). **Azure NetApp Files** (Account1) đáp ứng cả hai: hiệu năng cao nhất cho FSLogix, và volume SMB join AD DS qua *Active Directory connection*.

Azure Files (Account2/3) cũng hỗ trợ AD DS, nhưng hiệu năng thấp hơn ANF.""", ["anf", "storefs"])

X(151, """**Microsoft Endpoint Manager (Intune)** chỉ quản lý được máy đã **enroll Intune**. Với máy join AD on-premises, máy phải là **hybrid Microsoft Entra joined** mới enroll tự động (GPO auto-enrollment) được. Vì vậy cấu hình session host thành **hybrid Azure AD joined**.

Đổi kiểu host pool, load balancing hay image multi-session không giúp quản lý qua Intune. Windows 10 Enterprise single-session cũng enroll Intune bình thường khi đã hybrid join.""", ["intune", "intunecfg"])

X(152, """Thông số trong exhibit: pooled, **Max session limit 10**, **Depth-first**, **5 VM**.

- Số phiên đồng thời tối đa = 5 × 10 = **50**.
- Depth-first dồn phiên vào host có nhiều phiên nhất (chưa đầy). Vì vậy 5 phiên đầu đều vào **cùng một session host**.""", ["lb"])

X(153, """FSLogix Profile Container lưu profile tại đường dẫn trong registry **`VHDLocations`** (`HKLM\\SOFTWARE\\FSLogix\\Profiles`), ví dụ `\\\\storage.file.core.windows.net\\profiles`.

- CCDLocations dùng cho Cloud Cache, phức tạp hơn.
- ProfileDirSDDL đặt quyền thư mục.
- FlipFlopProfileDirectoryName đổi thứ tự tên thư mục (username_SID).""", ["fsreg", "fsfiles"])

X(154, """Session host dùng **ephemeral OS disk**, nên mọi thay đổi trên ổ OS mất khi reimage/deallocate.

- **A: cài FSLogix**: profile (gồm cache OneDrive) được giữ trong container trên share.
- **B: cài OneDrive sync app per-machine** (`OneDriveSetup.exe /allusers`): khuyến nghị cho multi-session/VDI. Có trong image, nên không phụ thuộc vào profile.

Per-user install sẽ cài vào profile từng người, không hợp với VDI. Application Masking và MSIX không cần.""", ["fsprofile", "optimize"])

X(155, """RDP Shortpath (UDP) do dịch vụ **Remote Desktop Services (TermService)** lắng nghe. Dịch vụ này chạy trong **`svchost.exe`** (`%SystemRoot%\\System32\\svchost.exe -k termsvcs`), dùng UDP 3390.

Vì vậy rule inbound của Windows Defender Firewall trỏ tới **svchost.exe** với service TermService.

Mstsc là client, rdpshell là shell của RemoteApp, raserver là Remote Assistance.""", ["shortpath"])

X(156, """FSLogix loại trừ/chuyển hướng thư mục profile bằng file **`redirections.xml`**. Giá trị registry **`RedirXMLSourceFolder`** chỉ tới thư mục (thường là share) chứa file đó. Khi người dùng đăng nhập, FSLogix tự copy file về từng session host.

Không đặt file thủ công lên 10 host.""", ["fsexclude", "fsreg"])

X(157, """Cập nhật image theo quy trình:

1. **Tạo VM1 từ image version 1.1.1** trong Compute Gallery.
2. **Cập nhật App1** trên VM1.
3. **Sysprep generalize VM1.**
4. **Capture VM1 thành image version mới** (ví dụ 1.1.2) trong Image1.

Sau đó tạo session host mới từ version mới.""", ["imgver", "sysprep"])

X(158, """FSLogix: **Exclude thắng Include**. Mỗi host đánh giá theo nhóm local của chính nó.

- **User1** (Group1, Group3) trên Host1: ODFC Include có Group1 nhưng **ODFC Exclude có Group3** → không dùng Office Container → **No**.
- **User2** (Group2) trên Host1: có ODFC (Include Group2). Trên Host2, ODFC Include chỉ có Group1 nên User2 không có Office Container. Vì vậy thiết lập Office sửa trên Host1 **không** theo sang Host2 → **No**.
- **User3** (Group3): Profile Include có Group3 trên **cả hai** host, nên shortcut desktop nằm trong profile container dùng chung → **Yes**.""", ["fsexclude", "fsodfc"])

X(159, """Khi bật **screen capture protection**, client nào không hỗ trợ sẽ không được bảo vệ hoặc không kết nối được (tùy cấu hình). Theo đáp án gốc, cả 4 client (Web, Windows Desktop trên Windows 11/10, Android bản mới nhất) đều kết nối được cả **full desktop** lẫn **App1**.

Các bản client mới cho Windows, macOS, web và Android/iOS đã hỗ trợ tính năng này. Screen capture protection áp dụng cho cả desktop và RemoteApp.""", ["screencap"], warn="Danh sách client hỗ trợ screen capture protection thay đổi theo thời gian. Nên kiểm tra bảng hỗ trợ trên trang Screen capture protection của Microsoft Learn.")

X(160, """Session host **Microsoft Entra joined**, profile của người dùng hybrid:

1. **Tạo storage account Premium file shares**: SSD, độ trễ thấp.
2. **Bật Microsoft Entra Kerberos authentication** cho Azure Files: session host Entra-joined xác thực SMB bằng Kerberos ticket do Entra ID cấp.
3. **Tạo file share.**

Sau đó gán quyền share-level/NTFS và cấu hình FSLogix.""", ["fileskerb", "storefs"])

X(161, """Cấu hình **Cloud Cache** trong `HKLM\\SOFTWARE\\FSLogix\\Profiles`:

- **`Enabled` = 1** (DWORD): bật Profile Container.
- **`CCDLocations`** (MULTI_SZ): `type=smb,connectionString=\\\\storage1...\\share1;type=smb,connectionString=\\\\storage2...\\share2`. Các vị trí cách nhau bằng `;`, và FSLogix ghi đồng thời lên cả hai.

Không dùng `VHDLocations` cùng lúc với CCDLocations.""", ["fscloudcache", "fsreg"])

X(162, """NetApp account đã có. Tiếp theo:

1. **Tạo capacity pool.**
2. **Cấu hình Active Directory connection** (cho volume SMB).
3. **Tạo volume SMB.**

Volume phải tạo sau khi có pool và AD connection.""", ["anf", "anfquick"])

X(163, """**Validation environment** (validation host pool) nhận bản cập nhật dịch vụ AVD **trước** các host pool khác để thử nghiệm. Không được tạo host pool mới và muốn ảnh hưởng ít nhất → bật validation environment cho **Pool2** (2 host, 20 người) thay vì Pool1 (100 người).

Scaling plan không liên quan đến cập nhật.""", ["validation"])

X(164, """Session host join AD DS Domain1:

- **storage1**: **join vào Domain1** (bật AD DS authentication cho Azure Files).
- **share1**: sau khi gán quyền share-level (RBAC), cần **cấp quyền NTFS** (Modify cho người dùng, Full control cho admin…) theo khuyến nghị FSLogix.

Không dùng SAS hay access key cho người dùng.""", ["filesad", "fsperm", "filesperm"])

X(165, """Application Masking:

- **Máy quản trị** (tạo rule): `FSLogixAppsSetup.exe` (cần cho Rule Editor test rule), `FSLogixAppsRuleEditorSetup.exe` và `FSLogixAppsJavaRuleEditorSetup.exe` (rule Java).
- **Session host**: chỉ cần **`FSLogixAppsSetup.exe`** (agent áp dụng rule). Rule Editor không cần trên host.""", ["fsapprule"])
