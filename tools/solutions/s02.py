# Lời giải Q41–Q80

X(41, """Data disk được gắn vào **máy ảo**, mà session host Host1 chính là một Azure VM. Vì vậy phải sửa VM **Host1** (Disks → Attach new disk).

Workspace, host pool và application group chỉ là các đối tượng logic của Azure Virtual Desktop. Chúng không chứa đĩa.""", ["addhost", "disks"])

X(42, """Đọc template:
- `hostPoolType: Personal` → mỗi session host chỉ dành cho **một người dùng**, tức **1 phiên**. maxSessionLimit = 999999 bị bỏ qua với personal.
- `personalDesktopAssignmentType: Automatic` → lần đầu kết nối, người dùng được broker gán vào **một session host còn trống bất kỳ (random)** trong pool, rồi gắn cố định với host đó.

Nếu là Direct thì admin phải gán sẵn VM cho từng người.""", ["assignpersonal", "terms"])

X(43, """Dòng **B-series (burstable)** tích lũy **CPU credit** khi dùng dưới mức baseline, rồi dùng credit để **burst** vượt baseline khi tải cao. Đó đúng là mô tả của đề.

- A-series: dòng cơ bản, không có credit.
- D-series: general purpose, hiệu năng ổn định.
- H-series: HPC.""", ["sizes"])

X(44, """Image **Windows 10/11 Enterprise multi-session + Microsoft 365 Apps** trên Marketplace **đã cài sẵn FSLogix**. Share1 cũng đã cấu hình quyền và xác thực bằng contoso.com. Vì vậy bước tiếp theo là **cấu hình Profiles** trên session host: registry/GPO `HKLM\\SOFTWARE\\FSLogix\\Profiles`, đặt `Enabled = 1` và `VHDLocations = \\\\storage1.file.core.windows.net\\share1`.

- B: tắt shared key không cần thiết.
- D: FSLogix dùng xác thực Kerberos qua AD (Azure AD DS), không dùng SAS.""", ["fsfiles", "fsreg", "fslogix"], warn="File gốc chọn A (cài FSLogix agent). Theo Microsoft, image multi-session + Microsoft 365 Apps đã có sẵn FSLogix, nên đáp án đúng là C. Web chấm theo C.", ans=["C"])

X(45, """Bảng: storage1 Standard GPv2, storage2 Premium BlockBlobStorage, storage3 Premium page blobs, storage4 Premium **FileStorage**.

- **Custom image** (file VHD) chỉ cần lưu như blob, nên **storage1 (Standard GPv2)** là rẻ nhất.
- **Profile containers** cần SMB file share hiệu năng cao. Chỉ **storage4 (Premium FileStorage)** cung cấp Azure Files Premium trên SSD. Block blob/page blob không phải SMB share.""", ["files", "storefs"])

X(46, """Azure chỉ hỗ trợ upload đĩa ở định dạng **VHD** và loại **fixed size**. VHDX và dynamic disk phải được chuyển đổi (`Convert-VHD`) trước khi dùng.

→ **Disk1 (VHD, Fixed size)**.""", ["customimage"])

X(47, """Nguồn để tạo nhiều session host phải là image đã **generalize (sysprep)**, tức đã xóa thông tin riêng của người dùng và máy.

- SourceVM1 *Specialized*: còn nguyên SID/tên máy.
- SourceVM3 đang ở *Audit mode*: chưa generalize, chỉ là trạng thái để cài đặt/kiểm tra.
- **SourceVM2 Generalized**: dùng được.""", ["sysprep", "imgver"])

X(48, """Yêu cầu: lưu trên **SSD**, **ít công quản trị**, **rẻ**.

- **Azure Files Premium**: SSD, dịch vụ PaaS SMB (không phải quản lý server), có thể join AD DS/Azure AD DS hoặc Entra Kerberos. Giá thấp hơn ANF ở quy mô nhỏ/vừa.
- Azure NetApp Files cũng SSD nhưng đắt hơn (capacity pool tối thiểu 1–4 TiB) và cấu hình phức tạp hơn.
- Azure Files Standard là HDD.
- Blob Premium không phải SMB share.""", ["storefs", "files"])

X(49, """Truy cập Azure Files bằng **thông tin đăng nhập Windows** (Kerberos qua AD) cần **quyền share-level** do các role Azure RBAC data-plane cấp: *Storage File Data SMB Share Reader/Contributor/Elevated Contributor*.

- **User1 / share1 (storage1)**: có *SMB Share Contributor* → **Yes**.
- **User2 / share4 (storage2)**: User2 chỉ có **Owner**. Owner là role **control plane** (quản lý tài khoản), không có data action SMB, nên không mount share bằng Windows credentials được → **No**. Ngoại lệ là khi bật *default share-level permission*, nhưng đề không cho dữ kiện đó.
- **User2 bật SMB Multichannel cho storage2**: đây là thao tác quản lý tài khoản (File share settings). Owner làm được → **Yes**. SMB Multichannel chỉ có ở tài khoản Premium FileStorage.""", ["filesrbac", "filesad"], warn="File gốc chọn Yes cho câu \"User2 can access share4\". Theo Microsoft Learn, role Owner không cấp quyền dữ liệu SMB, nên web chấm là No.")

X(50, """Host pool chỉ dùng **một image/OS** cho mọi session host, và HostPool1 đang chạy Windows 10. Một host pool chỉ có **một Desktop application group** (Appgroup1 đã có).

Muốn giao desktop **Windows 11**, phải **tạo host pool mới** với session host Windows 11, và host pool đó sẽ có Desktop app group riêng.

- Workspace mới hay scaling plan không đổi được OS.
- Thêm session host Windows 11 vào HostPool1 là sai thiết kế (một pool trộn OS).""", ["terms", "appgroups"])

X(51, """Muốn **kết nối** tới session host, người dùng phải có role **Desktop Virtualization User** trên **application group** của host pool đó (hoặc được gán vào app group).

- User1 (Group1, Group3): Group1 chỉ có *User Session Operator* trên Pool1 (quyền quản trị phiên: gửi tin, logoff) và *Virtual Machine User Login* trên VM (chỉ cần cho VM Microsoft Entra joined). Không ai gán AppGroup1 cho User1, nên User1 **không** kết nối được P1-0 → **No**.
- User2 / P1-0: không có quyền trên AppGroup1 → **No**.
- User2 / P2-0: Group3 có *Desktop Virtualization User* trên AppGroup2 (Pool2) → **Yes**.

*Desktop Virtualization Reader* trên subscription chỉ cho xem tài nguyên.""", ["rbac", "appgroups"], warn="File gốc chọn Yes cho \"User1 can connect to P1-0\". Theo Microsoft Learn, User Session Operator không cấp quyền kết nối, nên web chấm là No.")

X(52, """VPN gateway bắt buộc phải nằm trong subnet tên **GatewaySubnet** (khuyến nghị /27 trở lên). Nhưng Subnet1 = 10.10.0.0/16 đã **chiếm hết** address space 10.10.0.0/16 của VNet1, và subnet đang chứa 10 session host nên không thu nhỏ được.

Vì vậy phải làm trước tiên: **thêm một dải vào address space của VNet1** (ví dụ 10.11.0.0/24). Sau đó mới tạo GatewaySubnet trong dải mới và deploy gateway.

- B (thêm GatewaySubnet ngay) không làm được vì không còn IP trống.
- NSG không liên quan.""", ["peering"], warn="File gốc chọn B. Nhưng Subnet1 dùng hết /16 của VNet1 nên không thể tạo GatewaySubnet trước. Bước đầu tiên phải là sửa address space của VNet1 (C). Web chấm theo C.", ans=["C"])

X(53, """Application group chỉ đăng ký được vào **workspace cùng location với host pool** (East US). Resource group không quan trọng. Ngoài ra, mọi app group của cùng một host pool phải nằm chung một workspace.

Workspace1 (RG1, East US) và **Workspace3 (RG2, East US)** thỏa điều kiện → **Workspace1 và Workspace3**.""", ["appgroups", "terms"])

X(54, """- Ramp-up bắt đầu 08:00 với **Minimum percentage of hosts = 20%**: 20% × 20 host = **4 host** được bật.
- Load balancing của ramp-up là **Breadth-first**, nên phiên mới được **chia đều trên các host đang chạy**.

(Capacity threshold 60% chỉ quyết định khi nào bật thêm host.)""", ["scaling", "lb"])

X(55, """Mỗi ca có **400 người** cùng lúc, mỗi host chạy tối đa **16 người** → 400 / 16 = **25 session host**. Các ca không chồng nhau, nên tính theo một ca chứ không phải 1.200.

Theo khuyến nghị sizing multi-session của Microsoft, workload **Medium ≈ 4 người/vCPU**. 16 người / 4 = **4 vCPU** mỗi host (ví dụ D4s_v5).""", ["vmsizes"])

X(56, """Failover cluster cần **quorum** (đa số phiếu). Không có Cloud Witness (hay file share witness), cluster 2 node mất một node là mất quorum.

Vì vậy tối thiểu **3 node** để chịu được 1 node hỏng. Với 2 node thì bắt buộc phải có witness.""", ["s2d"])

X(57, """Ba cấu hình nằm ở ba chỗ khác nhau của host pool:

- **Scale factor 125%**: **RDP Properties** → Display settings → `desktopscalefactor:i:125`.
- **Registration key hết hạn sau 5 ngày**: **Overview** → Registration key → Generate new key, chọn ngày hết hạn.
- **Start VM on connect**: **Properties** của host pool → Start VM on connect = Yes.""", ["rdp", "addhost", "startvm"])

X(58, """- **Role**: User1 chỉ cần tạo/quản lý application group → **Desktop Virtualization Application Group Contributor** (least privilege). Desktop Virtualization Contributor cho quyền trên toàn bộ AVD, quá rộng.
- **Số app group**: mỗi app group gắn với **một host pool**. Pool1 (Windows Server 2019, pooled) và Pool2 (Windows 10 multi-session, pooled) mỗi pool cần một RemoteApp app group. Pool3 là **personal** và tại thời điểm ra đề không hỗ trợ RemoteApp. → **2** app group.

(Microsoft hiện đã cho phép RemoteApp trên personal host pool, nhưng đề thi dùng quy tắc cũ.)""", ["rbac", "appgroups"])

X(59, """Giống Q32: host pool ở **West US**, session host phải tạo từ image **generalized** có replica ở **cùng region**.

- Image1 (West US, Generalized) dùng được.
- Image2 là specialized.
- Image3 ở West Europe.
- Image4 vừa specialized vừa sai region.

→ **Image1 only**.""", ["imgver", "gallery"])

X(60, """Kết nối site-to-site gồm VPN gateway (VPNGW1) và **local network gateway** (LNGW1). LNGW1 mô tả mạng on-premises: IP public của thiết bị VPN và **danh sách address space on-prem** được route qua tunnel.

Mạng mới 192.168.11.0/24 chưa có trong LNGW1, nên Azure không route tới đó. Cách sửa: **thêm 192.168.11.0/24 vào Configuration (Address space) của LNGW1**.

- Connections, subnet và DNS của VNet1 không chứa thông tin route này.
- RDP Properties không liên quan.""", ["netconn"])

X(61, """Áp dụng license Windows (Azure Hybrid Benefit / quyền multi-tenant hosting) cho VM đã tạo nghĩa là đặt thuộc tính **LicenseType = Windows_Client** của **máy ảo**. Lệnh dùng:

`$vm = Get-AzVM ...; $vm.LicenseType = "Windows_Client"; Update-AzVM -ResourceGroupName ... -VM $vm`

Các cmdlet `*-AzWvd*` chỉ sửa đối tượng AVD (host pool, session host registration, workspace), không sửa license của VM.""", ["license"])

X(62, """Khi thêm session host qua portal, có thể chỉ định **custom configuration** để chạy cấu hình bổ sung sau khi tạo VM. Theo đề, loại cấu hình là **ARM template**, và file template phải được lưu ở nơi portal truy cập được qua URL, tức **Azure Blob Storage**.

- MSI/EXE không phải định dạng cấu hình của portal.
- SQL Database hay Netlogon/Sysvol không cung cấp URL cho Azure Resource Manager.""", ["addhost", "hostpool"])

X(63, """**Premium file shares (FileStorage)** chỉ hỗ trợ **LRS** và **ZRS**, **không hỗ trợ GRS/GZRS**. Vì vậy mức dự phòng cao nhất có thể chọn cho tài khoản Premium file share là **ZRS** (3 bản sao trên 3 availability zone).

**Premium account type** phải là **File shares**, vì FSLogix cần SMB share. Block blobs và page blobs không phải SMB.

Muốn dự phòng khác region thì dùng FSLogix Cloud Cache hoặc sao chép profile sang region khác.""", ["redundancy", "files", "storefs"], warn="File gốc chọn GRS. Nhưng tài khoản Premium FileStorage không hỗ trợ GRS (chỉ LRS/ZRS), nên web chấm theo ZRS.")

X(64, """Truy cập Azure Files bằng danh tính AD cần **2 lớp quyền**:

1. **Share-level (Azure RBAC)**: **Storage File Data SMB Share Contributor**, đủ quyền đọc/ghi/xóa. *Elevated Contributor* thêm quyền sửa ACL, vượt quá mức cần. *Reader* chỉ đọc.
2. **Directory/file-level (NTFS)**: **Modify** trên share1 để người dùng tạo và ghi file VHDX của mình. *List folder/read data* là không đủ.

Blob Data Contributor dành cho Blob, không phải Files.""", ["fsperm", "filesrbac", "filesperm"])

X(65, """**Microsoft Antimalware for Azure** được triển khai dưới dạng **VM extension** (IaaSAntimalware) trên từng VM, qua portal, PowerShell, ARM hoặc Azure Policy.

- GPO "Windows security features" không cài Microsoft Antimalware.
- RDP Properties không liên quan.
- Không có Windows feature nào tên như vậy.""", ["security"])

X(66, """Để bắt MFA cho mọi kết nối AVD:

- **Assignments → Cloud apps or actions**: chọn *Azure Virtual Desktop* (Windows Virtual Desktop).
- **Access controls → Grant**: *Require multifactor authentication*.

(Users cũng phải được chọn, nhưng đề hỏi 2 cài đặt gắn với tài nguyên và yêu cầu MFA.)""", ["ca", "cagrant"])

X(67, """Policy1 áp dụng cho User1 với app **Azure Virtual Desktop** và **không có condition** (không loại trừ location nào).

- Từ văn phòng Boston: không có named location bị loại trừ → vẫn bị hỏi MFA → **Yes**.
- Từ nhà: tương tự → **Yes**.
- Truy cập **Exchange Online** từ trong phiên AVD: Exchange Online không nằm trong Cloud apps của Policy1, nên policy này không áp dụng → **No**.""", ["ca", "cadevice"])

X(68, """**Đạt.** Session host join managed domain Azure AD DS. Trong domain có sẵn 2 GPO do bạn sửa được: **AADDC Users** và **AADDC Computers** (sửa bằng Group Policy Management trên máy đã join domain, với tài khoản thuộc AAD DC Administrators).

Thiết lập idle timeout (*Set time limit for active but idle Remote Desktop Services sessions*) có ở **cả User Configuration và Computer Configuration**: Administrative Templates → Windows Components → Remote Desktop Services → Remote Desktop Session Host → Session Time Limits. Vì vậy sửa GPO **AADDC Users** áp dụng được cho người dùng.""", ["aaddsadmin"])

X(69, """**Đạt.** Thiết lập *Session Time Limits* cũng có trong **Computer Configuration** → áp dụng qua GPO **AADDC Computers** cho các session host đã join Azure AD DS.

Sửa từ máy đã join managed domain bằng công cụ Group Policy Management (RSAT).""", ["aaddsadmin"])

X(70, """**Không đạt.** Trong RDP Properties của host pool, *Session behavior* chỉ có các tùy chọn như reconnection, bandwidth autodetect, network autodetect, compression. **Không có** cài đặt idle timeout cho phiên trên session host.

Idle timeout được đặt bằng **GPO/Intune** (Session Time Limits) trên session host.""", ["rdp"])

X(71, """Từ hộp thoại Save As của RemoteApp, người dùng có thể duyệt và chạy file .exe khác trên session host. Đây là hành vi bình thường của Windows, nên phải **kiểm soát ứng dụng ở cấp hệ điều hành**: **AppLocker** (hoặc Windows Defender Application Control) trên session host, chỉ cho chạy các ứng dụng được publish.

- Conditional Access và IAM chỉ kiểm soát ai đăng nhập/truy cập tài nguyên.
- RDP Properties không chặn việc chạy ứng dụng.""", ["applocker", "wdac", "security"])

X(72, """Policy: MFA cho AVD, **Sign-in frequency 1 giờ**.

- 09:10 subscribe Workspace1: client phải xác thực với AVD → lần đầu, bị hỏi MFA → **Yes**.
- 09:20 kết nối Pool1 Desktop: chỉ 10 phút sau lần xác thực, token còn hiệu lực (dưới 1 giờ) → **No**.
- 13:50 kết nối lại: đã quá 1 giờ kể từ lần xác thực → phải xác thực lại, kèm MFA → **Yes**.""", ["ca", "califetime"])

X(73, """Quyền truy cập desktop/app của AVD được cấp bằng **role assignment**: gán role **Desktop Virtualization User** cho người dùng/nhóm trên **application group** (portal: App group → Assignments).

- Không cần tạo role definition mới, vì role có sẵn.
- Thêm vào Remote Desktop Users/Administrators cục bộ không publish desktop cho người dùng, và Administrators vi phạm least privilege.""", ["rbac", "appgroups"])

X(74, """Admin1 đã có **Virtual Machine Contributor** (tạo VM). Để thêm session host, VM cần **registration token** của host pool khi cài agent.

- **Desktop Virtualization Session Host Operator** trên Pool1: quyền quản lý session host. Theo Microsoft Learn, role này không thêm host qua portal được, nhưng thêm được khi dùng một registration token hợp lệ.
- **Generate a registration token**: tạo token cho Admin1 dùng.

Host Pool Contributor có quyền rộng hơn mức cần. AAD DC Administrators không bắt buộc nếu dùng tài khoản join domain khác.""", ["rbac", "addhost"])

X(75, """**Không đạt.** Mục *Advanced* trong RDP Properties dùng để nhập trực tiếp chuỗi thuộc tính RDP (ví dụ `audiomode:i:0;...`). Các thuộc tính RDP do client áp dụng khi kết nối, **không có thuộc tính idle timeout** cho session host.

Dùng **GPO** (AADDC Users/Computers) hoặc Intune.""", ["rdp"])

X(76, """VM join AD on-premises, nên dùng **Group Policy Preferences → Local Users and Groups**: thêm `%LogonDomain%\\%LogonUser%` vào nhóm **Administrators** (cấu hình ở User Configuration, item-level targeting theo nhóm Department1). Mỗi người đăng nhập sẽ tự được thêm vào Administrators của chính VM đó.

- Role assignment Azure chỉ cấp quyền trên tài nguyên Azure, không phải nhóm local.
- Device setting trong Azure AD chỉ áp dụng cho máy Azure AD joined.""", ["assignpersonal"])

X(77, """Thông báo "*You may be viewing limited information. To get tenant-wide visibility…*" nghĩa là User1 chỉ thấy theo subscription. Muốn quản lý thông tin bảo mật **cả tenant** với least privilege, gán role **Security Administrator** của Microsoft Entra **cho contoso.com**.

Người có thể gán role Entra này: **Privileged Role Administrator** (hoặc Global Administrator; Privileged Role Admin là mức thấp nhất). Gán Security Admin ở cấp subscription hay root management group không đáp ứng.""", ["defender", "pim"])

X(78, """storage1 đã được join (xác thực) với fabrikam.com. Để session host lưu FSLogix trên Profiles1, cần 2 lớp quyền cho nhóm AVDusers (nhóm on-prem đã sync lên Entra ID):

- **Profiles1**: gán **NTFS permissions** (Modify cho người dùng trên thư mục) cho AVDusers.
- Mục **Fabrikam.com** (nhóm AVDusers): gán **Azure RBAC role** share-level, tức *Storage File Data SMB Share Contributor*. Role này chỉ gán được cho danh tính hybrid (được sync).

Không dùng SAS cho FSLogix. Computer account của storage1 đã tồn tại vì storage1 đã xác thực bằng fabrikam.com.""", ["fsperm", "filesrbac", "filesperm"])

X(79, """**Start VM on Connect** do **dịch vụ Azure Virtual Desktop** bật VM, nên role (có quyền `Microsoft.Compute/virtualMachines/start/action` và `read`) phải được gán cho **service principal "Azure Virtual Desktop"** (trước đây là *Windows Virtual Desktop*). Role có sẵn tương ứng là *Desktop Virtualization Power On Contributor*.

Managed identity của Host1 không được dùng: VM đang tắt không thể tự bật.""", ["startvm"])

X(80, """**Just-in-time VM access** (Defender for Cloud) hoạt động bằng cách thêm/xóa rule **NSG** (hoặc Azure Firewall) để mở cổng quản trị khi được yêu cầu. Vì vậy VM phải được bảo vệ bởi NSG trước.

Đáp án của đề là **gán NSG vào network interface của 5 session host**. JIT cấu hình rule trên NSG gắn vào NIC (và cũng hỗ trợ NSG ở subnet).

Azure Bastion và IAM của host pool không phải điều kiện của JIT.""", ["defender", "nsg"])
