# Lời giải Q246–Q275

X(246, """- **Host1**: Windows Server 2019 với security type **Trusted launch**. Trusted launch chỉ hỗ trợ VM **Generation 2**, nên chọn **Windows Server 2019 Datacenter – x64 Gen 2**. Windows Server (RDS) hỗ trợ nhiều phiên đồng thời.
- **Host2**: Windows 10, cần 15 người dùng đồng thời → phải là **Windows 10 Enterprise multi-session**. Security type Standard chạy được Gen 1, nên chọn **x64 Gen 1** như đáp án.

Windows 10 Enterprise (single-session) chỉ cho một người dùng.""", ["security", "customimage"])

X(247, """- **Pool1 (VNet1, East US) → Server1 (VNet3, Central US)**: **virtual network peering** (global peering). Lưu lượng đi trên backbone Microsoft bằng IP private.
- **Pool2 (VNet2, West US) → storage1 (East US)**: **private endpoint** cho storage1 trong VNet2. Truy cập qua IP private, đi trên backbone, và hoạt động khác region. Service endpoint của Storage chỉ hiệu quả trong cùng region.""", ["peering", "filespe"])

X(248, """Giống Q33: gallery ở West Europe, **image definition ở East US**. Nguồn cho image version phải **cùng region với image definition/version** đang tạo.

- VM1 (West Europe): **No**.
- VM2 (East US): **Yes**.
- VM3 (West US): **No**.""", ["imgver"])

X(249, """Host join domain và hybrid, nên dùng Group Policy:

- **Roaming user profiles**: đặt bằng **Computer Configuration** → *Set roaming profile path for all users logging onto this computer* (Administrative Templates → System → User Profiles), áp dụng cho mọi người dùng trên 5 host bằng một GPO. Cũng có thể đặt *RDS roaming profile path* trong Remote Desktop Services.
- **Folder Redirection**: chỉ có trong **User Configuration** → Policies → Windows Settings → Folder Redirection.""", ["optimize"])

X(250, """Để kiểm tra VM có dùng **quyền license Windows** (LicenseType = Windows_Client): theo đáp án, xem **Properties của Host1 trên Azure portal**, mục *Licensing / Azure Hybrid Benefit*.

Tài liệu AVD cũng hướng dẫn dùng `Get-AzVM ... | Select LicenseType`.
- License trong Entra admin center là license của **người dùng**.
- Get-WindowsDeveloperLicense dành cho developer license của ứng dụng UWP.""", ["license"])

X(251, """Trên Template1, chọn **Capture** → tạo image **generalized** (sau khi Sysprep) và lưu vào **Gallery1**. Portal tạo image definition/version trong gallery ngay trong luồng capture.

Image generalized đảm bảo mỗi session host có tên và SID riêng. Specialized giữ nguyên danh tính máy gốc. VM application definition dùng để đóng gói ứng dụng, không phải image OS.""", ["imgver", "sysprep"])

X(252, """Người dùng ngoài (Fabrikam) truy cập RemoteApp1 tạo ra hai nhóm chi phí:
- **Per-user access pricing** của AVD (thay cho license Windows/M365 của họ);
- **hạ tầng Azure**: **compute** (session host), **storage** (đĩa, profile), **networking** (băng thông ra).

Per-user access **không bao gồm** hạ tầng.""", ["license"])

X(253, """Image version 0.0.2 là mới nhất. Muốn SH2 dùng **0.0.1** với ít công nhất:

1. **Tạo VM SH2 từ image version 0.0.1** (chọn đúng version khi tạo VM).
2. **Thêm SH2 vào Pool1 làm session host**: cài agent với registration token (*Add session host* của Pool1).

Không cần sửa "Exclude from latest" hay tạo image mới.""", ["addhost", "imgver"])

X(254, """Yêu cầu: **mọi người dùng full desktop**, cả hai app cài trên mọi host, nhưng mỗi phòng ban **chỉ thấy app của mình**.

**FSLogix Application Masking** ẩn ứng dụng (file, registry, shortcut) theo user/group ngay trong phiên desktop. Sales thấy App1, Research thấy App2.

RemoteApp application group chỉ publish app riêng lẻ. Nó không ẩn app trong phiên **desktop**, vì người dùng desktop vẫn thấy mọi app cài trên host. MSIX app attach và RemoteApp streaming cũng không đáp ứng.""", ["fsapprule"], warn="File gốc chọn C (RemoteApp application groups). Nhưng người dùng phải dùng full desktop, và chỉ Application Masking ẩn được app trong phiên desktop. Web chấm theo A.", ans=["A"])

X(255, """- **1 subscription** là đủ: per-user access pricing được bật trên subscription chứa host pool, và chỉ tính tiền người dùng **ngoài tổ chức**.
- **Người dùng nội bộ**: license có sẵn quyền AVD, ví dụ **Microsoft 365 E5** (hoặc E3/F3/Windows E3).
- **Người dùng ngoài**: **per-user access pricing**.""", ["license"])

X(256, """QoS (DSCP marking) chỉ hiệu quả với lưu lượng **UDP trực tiếp**. Microsoft khuyến nghị **triển khai RDP Shortpath trước**, sau đó mới áp chính sách QoS.

Scaling plan, HPC VM hay nâng cấp Windows 11 không phải điều kiện.""", ["shortpath"])

X(257, """Tạo golden image bằng **Azure VM Image Builder** trên portal = tạo **Image templates** (resource `Microsoft.VirtualMachineImages/imageTemplates`).

Image Builder cần một **user-assigned managed identity** (Managed1) có quyền đọc/ghi image, gallery và resource group. User, group và service principal không dùng được làm identity của template.""", ["imagebuilder"])

X(258, """Backup Azure file share dùng **Recovery Services vault**, nên phải tạo vault trước rồi cấu hình backup cho share1.

Storage account và share đã có. Backup vault không hỗ trợ Azure Files (bản snapshot).""", ["backup"])

X(259, """Kết nối VNet1 với mạng on-prem bằng VPN site-to-site cần:

- **Virtual network gateway** (VPN gateway trong GatewaySubnet của VNet1).
- **Local network gateway**: mô tả thiết bị VPN và dải IP on-prem.
- **Connection** loại **Site-to-site (IPsec)**.

VNet-to-VNet dùng giữa hai VNet. Không cần public IP cho từng session host hay public load balancer.""", ["netconn"])

X(260, """Một image dùng để tạo **nhiều** session host phải được **generalize (Sysprep)**, để mỗi VM có SID và tên riêng.

- FSLogix agent và registry có thể giữ trong image (khuyến nghị cài sẵn).
- Subnet và resource group của VM nguồn không ảnh hưởng.""", ["sysprep", "customimage"])

X(261, """Kết nối tới session host **Microsoft Entra joined** từ máy **không cùng Entra join** (Device1 registered, Device3 Android) khi chưa bật SSO: thêm **custom RDP property `targetisaadjoined:i:1`** vào Pool1. Một lần sửa áp dụng cho mọi thiết bị. Hoặc bật SSO (`enablerdsaadauth:i:1`).

Sửa RDP-Tcp trên từng client tốn công và không giải quyết xác thực.""", ["entrajoin", "rdp"])

X(262, """Peering **không bắc cầu**:
- VNet1 ↔ VNet2 có peering, nhưng phía VNet2→VNet1 đặt *Traffic to remote virtual network = **Block***.
- VNet2 ↔ VNet3 có peering.
- **VNet1 và VNet3 không peering trực tiếp.**

Các câu:
- **Host1 → Host2**: VNet2 chặn lưu lượng sang VNet1, nên phản hồi ping không về được → **No**.
- **Host1 → Host3**: không có peering trực tiếp. *Allow forwarded traffic* chỉ có tác dụng khi VNet2 có NVA/gateway và UDR định tuyến, đề không có → **No**.
- **Host2 → Host3**: peering hai chiều đều Allow → **Yes**.""", ["peering"], warn="File gốc chọn Yes cho \"Host1 can ping Host3\". VNet peering không bắc cầu, và đề không có NVA hay route nào trong VNet2, nên web chấm là No.")

X(263, """Private Link cho **kết nối RDP tới host pool**:

- **C**: Microsoft yêu cầu **re-register resource provider Microsoft.DesktopVirtualization** trên subscription trước khi dùng Private Link cho AVD lần đầu.
- **D**: tạo private endpoint cho Pool1 với sub-resource **connection**.

Feed và global là sub-resource của **workspace**, không phải host pool.""", ["privatelink"])

X(264, """**Per-user access pricing** được bật ở cấp **Azure subscription** (Azure Virtual Desktop → Per-user access pricing → Enroll Sub1). Mọi người dùng ngoài kết nối tới host pool trong subscription đó sẽ được tính phí.

Không cấu hình theo user, host, pool hay app group.""", ["license"])

X(265, """Triển khai **ARM template** bằng PowerShell: **`New-AzResourceGroupDeployment -ResourceGroupName RG -TemplateFile AVD.json`**.

- New-AzWvdHostPool chỉ tạo host pool.
- New-AzWvdRegistrationInfo tạo token.
- New-AzResource tạo từng tài nguyên riêng.""", ["hostpool"])

X(266, """Azure VM Image Builder là resource provider **Microsoft.VirtualMachineImages**. Phải **đăng ký provider** này trước, cùng với Microsoft.Compute, Microsoft.Storage, Microsoft.KeyVault, Microsoft.Network nếu chưa có.

Sau đó tạo managed identity và image template. Gallery là nơi lưu kết quả, có thể tạo sau.""", ["imagebuilder"])

X(267, """Trước khi dùng **Private Link** cho AVD, Microsoft yêu cầu **re-register resource provider Microsoft.DesktopVirtualization** trên subscription. Sau đó mới tạo private endpoint (connection) cho Pool1.

- Tắt public access là bước sau, tùy chọn.
- Shortpath và service endpoint không liên quan.""", ["privatelink"])

X(268, """Thông báo "*your account is not configured to sign in*" trên session host **Microsoft Entra joined**: người dùng thiếu role đăng nhập VM. Gán **Virtual Machine User Login** (ở cấp resource group/VM) theo least privilege.

- Virtual Machine Administrator Login cấp quyền admin, vượt mức cần.
- Các role Contributor không cấp quyền đăng nhập.""", ["entrajoin"])

X(269, """**MSIX app attach** (bản cũ) dựa trên Kerberos để session host truy cập share chứa image. Đáp án gốc: chỉ hỗ trợ **AD DS**.

Tài liệu Microsoft cho thấy MSIX app attach hỗ trợ cả **AD DS và Microsoft Entra Domain Services**. Bản **app attach** mới hỗ trợ thêm session host Microsoft Entra joined (với Azure Files + Entra Kerberos).""", ["msix"], warn="Đáp án phụ thuộc phiên bản tài liệu. Microsoft Learn ghi MSIX app attach hỗ trợ AD DS và Microsoft Entra Domain Services (lựa chọn C), còn app attach mới hỗ trợ cả Entra ID. Đáp án B là của file gốc.")

X(270, """**`Get-MpComputerStatus`** (module Defender) cho biết trạng thái Microsoft Defender Antivirus: AMServiceEnabled, RealTimeProtectionEnabled, phiên bản signature…

- Get-DscConfigurationStatus dành cho DSC.
- Get-KdsConfiguration dành cho KDS (gMSA).
- Get-BCStatus dành cho BranchCache.""", ["security"])

X(271, """Thêm VM có sẵn vào host pool:

- **E**: cài **Azure Virtual Desktop Agent** (tên cũ trong đề: *Remote Desktop Services Infrastructure Agent*) cùng Boot Loader.
- **D**: khi cài agent, nhập **registration token** của Pool1.

AVD không dùng RD Connection Broker (broker do Microsoft quản lý). Azure Connected Machine agent dành cho Azure Arc.""", ["addhost"])

X(272, """Storage Spaces Direct với **mirror 3 chiều** (mặc định cho cluster từ 3 node) chịu được **2 lỗi phần cứng đồng thời** (ổ đĩa hoặc server), dù cluster có bao nhiêu node.

Đáp án gốc (4) dựa trên lý luận "mất tối đa một nửa số node mà cluster vẫn giữ quorum". Nhưng dữ liệu chỉ có 3 bản sao, nên nếu mất 3 node cùng lúc có thể mất cả 3 bản sao của một phần dữ liệu.""", ["s2d"], warn="Theo tài liệu Storage Spaces Direct (fault tolerance), mirror 3 chiều chịu được tối đa 2 lỗi đồng thời. File gốc chọn 4 (C). Web chấm theo A (2).", ans=["A"])

X(273, """Session host **Microsoft Entra joined**, tenant hybrid. Azure Files cho FSLogix cần bật **Microsoft Entra Kerberos** cho storage account/share. Session host nhận Kerberos ticket từ Entra ID để mount SMB, còn quyền NTFS dựa trên SID của user hybrid.

- Entra Domain Services dành cho host join managed domain.
- Security profile (Maximum security/compatibility) chỉ chọn giao thức và mã hóa SMB.""", ["fileskerb"])

X(274, """Yêu cầu: **failover/failback có kiểm soát mỗi 6 tháng**, ít chi phí và công quản trị → **active-passive**. Môi trường West US được chuẩn bị sẵn (host pool, image, profile replicate) nhưng chỉ bật khi diễn tập hoặc có sự cố.

- Active-active tốn chi phí chạy song song.
- Azure Backup không cung cấp failover giữa region.""", ["bcdr"])

X(275, """Khi tạo host pool/session host bằng **Azure portal**, tab Virtual Machines có tùy chọn **"Confirm I have an eligible Windows license with multi-tenant hosting rights"**. Tùy chọn này đặt LicenseType = Windows_Client cho cả 20 VM.

Intune, Autopilot và runbook không phải công cụ triển khai session host.""", ["license", "hostpool"])
