# Lời giải Q166–Q215

X(166, """**Per-user access pricing** (dành cho người dùng bên ngoài) thay cho license Windows Enterprise per-user. Nó chỉ áp dụng cho session host chạy **Windows client OS**: Windows 10/11 Enterprise và multi-session.

Session host **Windows Server** (Pool3, Pool4) vẫn cần **RDS CAL**, per-user access pricing không thay thế được.

→ **Pool1 và Pool2.**""", ["license"])

X(167, """Ứng dụng **chỉ có mặt trong phiên người dùng** (không cài cố định trên host) → **app attach**. Image ứng dụng được mount/đăng ký khi người dùng đăng nhập và gỡ khi đăng xuất.

*Start menu* và *file path* là các nguồn dành cho ứng dụng đã **cài sẵn** trên session host. FSLogix Profile Container không phải nguồn ứng dụng.""", ["msix", "publishapps"])

X(168, """Bắt xác thực lại mỗi 8 giờ = **Conditional Access → Session → Sign-in frequency = 8 giờ**, áp dụng cho app Azure Virtual Desktop. Tạo một policy trong Microsoft Entra admin center là ít công nhất.

User settings của Entra, validation environment và JIT không đặt được tần suất đăng nhập.""", ["califetime", "ca"])

X(169, """Kết nối tới VM chỉ có IP private **bằng Azure CLI + Remote Desktop client (mstsc) trên Windows** = tính năng **native client** của **Azure Bastion**. Tính năng này cần SKU **Standard** trở lên (`az network bastion rdp`).

Application Gateway và Front Door là dịch vụ web (HTTP/HTTPS), không chuyển tiếp RDP.""", ["security"])

X(170, """Người dùng **cloud-only** và session host **Microsoft Entra joined**: không có AD DS, nên không thể dùng Azure NetApp Files. ANF SMB bắt buộc phải join AD DS hoặc Entra Domain Services.

Lựa chọn khả thi là **Azure file shares** với **Microsoft Entra Kerberos**. Microsoft hiện hỗ trợ cả danh tính cloud-only (preview). Đường dẫn profile đặt trong **`HKLM\\Software\\FSLogix\\Profiles\\VHDLocations`**.""", ["fileskerb", "fsreg", "storefs"], warn="File gốc chọn Azure NetApp Files. ANF chỉ hỗ trợ SMB qua AD DS/Entra DS, nên không dùng được với tài khoản cloud-only trên host Entra-joined. Web chấm Storage type = Azure file shares.")

X(171, """Per-user access pricing được bật ở cấp **subscription** (Sub1 đã có AVD). Người dùng nội bộ đã có M365 E5 (bao gồm quyền dùng AVD). Người dùng Fabrikam sẽ được tính phí theo tháng **khi họ kết nối**.

Vì vậy bước đầu tiên chỉ là **thêm người dùng Fabrikam vào application group chứa App1**. Không cần host pool hay subscription mới, và mua license F3 tốn hơn.""", ["license", "appgroups"])

X(172, """App attach (MSIX/AppX/CIM) hỗ trợ session host chạy **Windows 10/11 Enterprise** và **multi-session**, cả personal lẫn pooled.

- Pool1 (Windows 11 Enterprise, personal) dùng được.
- Pool2 (Windows 10 multi-session) dùng được.
- Pool3 chạy **Windows 10 Pro**, không được hỗ trợ.
- Pool4 chạy **Windows Server 2022**. Theo đề, Windows Server không được hỗ trợ.

→ **Pool1 và Pool2.**""", ["msix"])

X(173, """Để bật **Microsoft Entra authentication cho RDP** (SSO), dùng Microsoft Graph sửa đối tượng `remoteDesktopSecurityConfiguration` với `isRemoteDesktopProtocolEnabled = true` trên service principal của các app:

- **Windows Cloud Login** (`270efc09-cd0d-444b-a71f-39af4910ec45`): đáp án của câu này.
- Microsoft Remote Desktop (`a4a365df-...`).

"Azure Windows VM Sign-In" là app cũ. App Azure Virtual Desktop chỉ dùng cho feed/kết nối.""", ["sso"])

X(174, """FSLogix rule sets (Application Masking) gán theo **user/group có SID AD**. Trên session host Microsoft Entra joined, chỉ người dùng **hybrid** (đồng bộ từ AD DS) mới có SID AD để rule áp dụng.

- User1 (member cloud-only) không có SID AD.
- **User2** (sync) có.
- User3 (guest) không có.

→ **User2 only.**""", ["fsapprule"])

X(175, """Chuyển MSI thành ứng dụng app attach:

1. **MSIX Packaging Tool**: chuyển App1 (MSI) thành **gói MSIX**.
2. **msixmgr.exe**: giải nén gói MSIX vào image **VHDX** (hoặc CIM).
3. **Lưu VHDX trên Azure Files** (SMB share mà session host đọc được).
4. **Thêm MSIX package vào host pool**, rồi gán cho người dùng/app group.

Convert-VHD không tạo được image app attach từ MSI.""", ["msixappattach", "msix"])

X(176, """Danh sách thư mục **loại trừ** khỏi profile container được khai báo trong **`redirections.xml`** (thẻ `<Exclude>`/`<Includes>`). Đặt file ở thư mục do `RedirXMLSourceFolder` chỉ định để FSLogix copy về `%localappdata%`.

Các tên còn lại không phải file cấu hình của FSLogix.""", ["fsexclude"])

X(177, """Yêu cầu: hỗ trợ **Windows Server**, roaming dữ liệu và thiết lập, lưu **trên cloud**, hỗ trợ **OneDrive trong pooled host pool** → **FSLogix profile containers**. FSLogix hỗ trợ Windows Server RDS và Windows multi-session, lưu trên Azure Files/ANF, và giữ cache OneDrive trong container.

- User Profile Disks không khuyến nghị cho AVD (phụ thuộc RDS, không roaming đa host tốt).
- Enterprise State Roaming chỉ đồng bộ một số thiết lập.
- OneDrive không roaming toàn bộ profile.""", ["fslogix", "fsprofile"])

X(178, """`PreventLoginWithFailure = 1` (và nên đặt `PreventLoginWithTempProfile = 1`): nếu FSLogix **không gắn được profile container**, người dùng **bị chặn đăng nhập** thay vì nhận profile cục bộ/tạm.

- DeleteLocalProfileWhenVHDShouldApply xóa profile cục bộ cũ.
- ProfileType chọn chế độ đọc/ghi.
- NoProfileContainingFolder bỏ thư mục cha.""", ["fsreg"])

X(179, """Image app attach (VHD/VHDX/CIM) phải nằm trên **SMB file share** mà session host truy cập được: **Azure Files**, Azure NetApp Files hoặc **file server Windows**. Session host mount image qua đường dẫn UNC. **Blob container không dùng được.**

- share1 (Azure Files): dùng được.
- share2 (share trên VM Windows Server): dùng được.

→ **share1 hoặc share2.**""", ["msixappattach", "msix"], warn="File gốc chọn C (cont1 hoặc cont2 trong Blob). Theo Microsoft Learn, image app attach phải nằm trên SMB share (Azure Files, ANF hoặc file server). Web chấm theo B.", ans=["B"])

X(180, """Chuẩn bị session host cho **Teams mới** trên AVD:

- **Remote Desktop WebRTC Redirector Service**: bắt buộc để tối ưu media.
- **Microsoft Visual C++ Redistributable** bản mới nhất: điều kiện tiên quyết.

Sau đó đặt `IsWVDEnvironment` và cài Teams (MSIX, per-machine). Windows App là client phía người dùng. .NET 4.8 và XNA không cần.""", ["teams"])

X(181, """Private Link của AVD có 3 sub-resource:

- **connection** → **host pool** (Pool1): kết nối RDP tới session host.
- **feed** → **workspace** (Workspace1): tải danh sách tài nguyên.
- **global** → cũng là một **workspace** (khuyến nghị dùng một workspace placeholder riêng): dùng cho khám phá feed ban đầu, mỗi deployment chỉ cần một.

App group và session host không có private endpoint.""", ["privatelink"])

X(182, """- **GPU**: session host dùng **NV-series** (có GPU) → app dùng được GPU → **Yes**.
- **Licensing**: người dùng nội bộ có M365 E5 (đủ quyền AVD). Người dùng ngoài được tính theo **per-user access pricing** đã đăng ký cho subscription. Không cần mua license riêng → **Yes**.
- **Persistent**: dùng **FSLogix profile containers** nên thay đổi đi theo người dùng giữa các host → **Yes**.

Năng lực: 3 × 15 × 8 = 360 phiên, đủ cho 300 người dùng đồng thời.""", ["license", "fsprofile", "gpu"])

X(183, """- **Xử lý audio/video Teams trên máy client**: session host phải cài **Remote Desktop WebRTC Redirector Service** (và IsWVDEnvironment). Khi đó media được chuyển hướng (offload) về client.
- **Hardware encoding**: trên **client**, đặt `HKCU\\SOFTWARE\\Microsoft\\Terminal Server Client\\Default\\AddIns\\WebRTC Redirector\\UseHardwareEncoding` = DWORD **1**.""", ["teams"])

X(184, """Để OneDrive tự chạy khi mở RemoteApp:

- **A**: phải **gán người dùng vào AppGrp1** thì mới dùng được App1.
- **C**: trên **session host**, đặt `HKLM\\Software\\Microsoft\\Windows\\CurrentVersion\\Run\\OneDrive` = `"C:\\Program Files\\Microsoft OneDrive\\OneDrive.exe" /background`. Khi phiên RemoteApp bắt đầu, OneDrive tự khởi động (biểu tượng hiện ở khay hệ thống cục bộ).

Đặt key trên Device1 chỉ chạy OneDrive cục bộ. RDP Advanced không chạy được tiến trình.""", ["publishapps"])

X(185, """Case Northwind: **App1 yêu cầu độ phân giải 1280 × 1024**. Độ phân giải phiên được đặt trong **RDP Properties → Display settings** của host pool (`desktopwidth:i:1280`, `desktopheight:i:1024`, hoặc `desktop size id`).

Scaling plan chỉ bật/tắt host theo lịch, không liên quan đến yêu cầu ứng dụng. Connection information và Session behavior cũng không đặt độ phân giải.""", ["rdp"], warn="File gốc chọn B (scaling plan). Yêu cầu của App1 trong case là độ phân giải 1280x1024, thuộc Display settings trong RDP Properties. Web chấm theo D.", ans=["D"])

X(186, """Case Northwind: OneDrive phải chạy khi người dùng mở **RemoteApp**.

- Cài **OneDrive sync app** (per-machine) trên **session host only**, vì ứng dụng chạy trong phiên từ xa.
- Cấu hình registry OneDrive (`HKLM\\...\\Run`, `/background`) cũng **chỉ trên session host**.

Không cần làm gì trên thiết bị client.""", ["publishapps", "optimize"])

X(187, """Case Northwind: session host join **Microsoft Entra Domain Services**. Người dùng phải truy cập share1 bằng **tài khoản Microsoft Entra**, và profile FSLogix nằm trong share1.

Vì vậy bật **Microsoft Entra Domain Services authentication** cho storage1, tức "join" storage1 vào managed domain. Sau đó gán quyền share-level và NTFS.

Join vào AD DS on-prem không khớp với host join Entra DS. Không cần share hay blob mới.""", ["filesaadds"])

X(188, """Template ADMX cục bộ:

- **fslogix.admx** → `C:\\Windows\\PolicyDefinitions`
- **fslogix.adml** (ngôn ngữ en-US) → `C:\\Windows\\PolicyDefinitions\\en-US`

Sau đó mở `gpedit.msc` để thấy mục FSLogix trong Administrative Templates. Với domain thì copy vào Central Store `\\\\domain\\SYSVOL\\...\\Policies\\PolicyDefinitions`.""", ["fsreg"])

X(189, """Người dùng được gán cho:
- **application group** (mọi loại pool): AppGrp1, AppGrp2;
- **session host** của **personal** host pool (direct assignment): Host2.

Host1 thuộc pool **pooled**, không gán user trực tiếp được. Host pool cũng không có mục gán người dùng.

→ **Host2, AppGrp1, AppGrp2.**""", ["assignpersonal", "appgroups"])

X(190, """Câu này dựa trên giải pháp **scaling tool cũ dùng Azure Automation** (runbook + Logic App). Giải pháp này bật thêm host khi số phiên vượt ngưỡng (`SessionThresholdPerCPU`…).

- "Phân phối phiên mới **trên mọi host đang chạy**" = **breadth-first**.
- Azure Load Balancer không dùng cho AVD (broker tự cân bằng).

Hiện nay nên dùng **Autoscale scaling plan**.""", ["scaling", "lb"])

X(191, """- **Validation environment** cấu hình trong exhibit quyết định thời điểm nhận cập nhật dịch vụ. Theo đáp án gốc, Pool1 (pool thường) nhận cập nhật **theo chu kỳ ~30 ngày**, sau khi các pool validation đã nhận trước.
- **Depth-first** → kết nối mới vào host **có nhiều phiên nhất nhưng chưa đạt max session limit**.""", ["validation", "lb"])

X(192, """Runbook Azure Automation nên xác thực tới Azure bằng **managed identity** (system- hoặc user-assigned) của Automation account. Gán role (ví dụ *Desktop Virtualization Power On Off Contributor*) cho identity đó. Không phải quản lý secret hay chứng chỉ.

**Run As account đã bị Microsoft ngừng** (9/2023). gMSA và Connection asset tốn công hơn.""", ["automation", "scaling"])

X(193, """Counter RemoteFX Graphics trong Performance Monitor được chia theo **session ID** (ví dụ `RemoteFX Graphics(*)\\...` có instance `Session 3`). Lệnh **`qwinsta`** (`query session`) liệt kê các phiên trên host kèm **ID**.

- `whoami` cho biết tên user.
- `Get-ComputerInfo` và `Get-LocalUser` không cho session ID.""", ["remotefx"])

X(194, """Azure Backup với **Recovery Services vault** hỗ trợ **Azure VM** (WVDVM-0) và **Azure file share** (share1).

- **Image trong Compute Gallery** (Image1) không phải đối tượng được backup.
- Image2 lưu dạng VHD trong Blob. Blob chỉ được backup qua **Backup vault** (operational/vaulted backup), không phải đối tượng image.

→ **WVDVM-0 và share1.**""", ["backup"])

X(195, """Sao lưu FSLogix trên ANF bằng **snapshot policy**:

1. **Đăng ký tính năng snapshot policy** cho subscription (bước cần thiết khi tính năng còn preview).
2. **Tạo snapshot policy** (hourly/daily/weekly/monthly) trong NetApp account.
3. **Gán snapshot policy cho volume** chứa profile.""", ["anfquick"])

X(196, """Đăng xuất người dùng khỏi session host AVD (ARM) dùng **`Remove-AzWvdUserSession`** (module Az.DesktopVirtualization), kết hợp `Get-AzWvdUserSession` để lấy danh sách.

`Invoke-RdsUserSessionLogoff` thuộc bản AVD Classic (đã ngừng). Invoke-RestMethod và Remove-Alias không liên quan.""", ["bcdr", "drain"])

X(197, """**Start/Stop VMs during off-hours** (bản v1 trên Azure Automation) dùng các **Automation variable**. Ví dụ biến `External_ExcludeVMNames` liệt kê VM **không bao giờ bị tắt**.

Diagnostic settings, action group và task không quyết định danh sách loại trừ.""", ["automation"])

X(198, """Để session host có thể failover sang US West bằng **Azure Site Recovery**, bước đầu tiên là **tạo Recovery Services vault** (ở region đích). Sau đó bật replication cho VM và tạo recovery plan.

Snapshot hay storage GRS không cung cấp failover cho VM. Tạo host pool mới là chiến lược khác (active-passive), không phải bước đầu cho failover VM.""", ["asr", "bcdr"])

X(199, """**Đạt.** **Drain mode** (*Allow new sessions = No*) ngăn broker đưa **phiên mới** vào Host1, trong khi **phiên đang có vẫn tiếp tục**. Đây đúng là tính năng dùng khi bảo trì.""", ["drain"])

X(200, """**Không đạt.** JIT VM access chỉ mở/đóng cổng quản trị (RDP 3389) qua NSG. Lưu lượng AVD đi qua reverse connect, nên JIT không ảnh hưởng tới việc broker gán phiên mới.""", ["drain", "defender"])

X(201, """**Không đạt.** Xóa Host1 khỏi host pool làm host **mất đăng ký**, và các phiên hiện tại bị ảnh hưởng. Đây không phải thao tác tạm thời để bảo trì. Nên dùng **drain mode**.""", ["drain"])

X(202, """Kịch bản **"stop VMs based on CPU utilization"** của Start/Stop VMs (v1) dựa vào dữ liệu hiệu năng của VM gửi về Azure Monitor. Theo đáp án gốc, cần **cấu hình Diagnostic settings** (guest diagnostics) trên VM để thu metric CPU dùng cho alert/runbook.

Agent AVD, change tracking và power management không cung cấp dữ liệu này.""", ["automation", "alerts"])

X(203, """Yêu cầu: failover **thủ công**, **nhanh**, người dùng chọn **một icon** trong client.

Giải pháp **active-passive**: tạo thêm **host pool ở West US** (cùng image, cùng profile replicate), đăng ký vào workspace. Khi có sự cố, admin chuyển assignment hoặc bật host ở West US, và người dùng vẫn mở cùng một tài nguyên.

- ASR replicate VM nhưng failover chậm hơn và không dùng cho pooled.
- Thêm host ở region khác vào cùng pool là không được hỗ trợ.
- Gallery replica và backup không phải giải pháp failover.""", ["bcdr"])

X(204, """**Azure Virtual Desktop Insights** đọc dữ liệu từ **Log Analytics workspace**. Diagnostic settings của host pool, workspace và app group phải gửi về Log Analytics. Session host cũng gửi perf counter/event qua Azure Monitor Agent (DCR).

Event Hub và storage account không dùng được cho Insights.""", ["insights", "diag"])

X(205, """**Validation environment** cho host pool nhận **cập nhật dịch vụ AVD sớm** (bao gồm tính năng mới/preview) **trước** các pool production. Nhờ đó bạn phát hiện lỗi trước khi bản cập nhật tới mọi người.

Nó không kiểm tra bảo mật, dung lượng hay failover.""", ["validation", "advisor"])

X(206, """Windows có scheduled task **LPRemove** (và cơ chế *cleanup of unused language packs*) tự gỡ language pack không được dùng. Bật Group Policy **"Turn off cleanup of unused language packs"** (*Computer Config → Admin Templates → Control Panel → Regional and Language Options*), hoặc tắt task LPRemove, để giữ gói tiếng Pháp.

Các cài đặt international, time zone hay ẩn Time & language không ngăn được việc gỡ gói.""", ["lang"])

X(207, """Kích hoạt Windows cho VM Azure dùng **Azure KMS**: **`azkms.core.windows.net`** (trước đây là `kms.core.windows.net`), cổng **TCP 1688**. Điểm cuối này nằm trong danh sách *Required FQDNs* của AVD.""", ["fqdn"])

X(208, """Trùng ý với Q151. Để Intune (Endpoint Manager) quản lý cập nhật bảo mật, máy phải **enroll Intune**. Máy join AD on-prem cần **hybrid Microsoft Entra join**, rồi auto-enroll (hoặc co-management).

Đổi kiểu pool, load balancing hay image không giúp gì.""", ["intune"])

X(209, """Cùng bảng tài nguyên như Q194. Recovery Services vault (Vault1) hỗ trợ backup **Azure VM** và **Azure file share**:

- AVDVM-0: được.
- share1: được.
- Image1 (image trong gallery): không có backup.
- Image2 (VHD trong Blob): blob chỉ được backup bằng **Backup vault**, không phải Recovery Services vault.

→ **AVDVM-0 và share1.**""", ["backup"], warn="File gốc chọn E (cả 4 tài nguyên), mâu thuẫn với Q194 có cùng dữ kiện. Recovery Services vault không backup được image trong gallery hay blob. Web chấm theo B.", ans=["B"])

X(210, """**Không đạt.** Auto-shutdown tắt VM theo giờ cố định, làm **ngắt mọi phiên đang hoạt động**. Nó không ngăn phiên mới trước khi tắt.

Dùng **drain mode**.""", ["drain"])

X(211, """Chịu được sự cố **một datacenter** (zone) trong East US với chi phí thấp nhất:

- **HostPool1**: triển khai session host trải trên **availability zones**.
- **storage1** (profile): dùng **ZRS**. Dữ liệu được sao chép đồng bộ qua 3 zone, rẻ hơn GRS/GZRS, và đủ vì yêu cầu chỉ là chịu lỗi trong một region.""", ["bcdr", "redundancy", "avset"])

X(212, """Profile nằm trên **Azure NetApp Files** (Volume1). Để **người dùng tự khôi phục file**, tạo **snapshot policy** cho Volume1. Snapshot xuất hiện trong thư mục `~snapshot`/Previous Versions của share SMB, nên người dùng tự lấy lại file được.

Azure Backup (Recovery Services/Backup vault) dành cho Azure Files hay VM, và khôi phục do admin thực hiện. Tạo volume mới không giải quyết vấn đề.""", ["anfquick"])

X(213, """**RDP Shortpath for managed networks** cần: bật trên **session host**, client có **đường đi trực tiếp** (VPN/ExpressRoute) và **client hỗ trợ** (Windows App/Remote Desktop client). **Web client không dùng RDP Shortpath**.

- User2 (Web), Location1 → Host1: web client → **No**.
- User1 (Windows), Location1 → Host2: Host2 chưa cấu hình Shortpath → **No**.
- User1 (Windows), Location2 (Internet) → Host1: theo đáp án gốc → **Yes**. RDP Shortpath for **public networks** (STUN/TURN) được bật mặc định trên host mới.""", ["shortpath"], warn="File gốc chọn Yes cho câu User2 (web client). Theo Microsoft Learn, web client không hỗ trợ RDP Shortpath, nên web chấm là No.")

X(214, """**Virtual network peering** (kể cả **global peering** giữa East US và West US) đưa lưu lượng giữa hai VNet đi **hoàn toàn trên backbone của Microsoft**, qua IP private.

- Service endpoint dành cho dịch vụ PaaS.
- Route table không tự kết nối hai VNet.
- Traffic Manager là cân bằng DNS.""", ["peering"])

X(215, """Pool1 là **personal** (Windows 10), Pool2 là pooled Windows Server 2019, cả hai ở East US. Phương án DR **ít công và chi phí nhất** theo đề: **Azure Site Recovery plan**, replicate các VM sang West US và failover có kịch bản.

Tạo hai host pool mới ở West US tốn chi phí duy trì hơn. Regenerate token hay logoff không phải DR.""", ["asr", "bcdr"])
