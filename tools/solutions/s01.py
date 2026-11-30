# Lời giải Q1–Q40. X(id, text, refs, warn=None). Text: đoạn cách nhau bằng dòng trống, hỗ trợ **đậm**, `code`, "- " gạch đầu dòng.

X(1, """Email discovery (tìm feed bằng email) hoạt động nhờ một bản ghi DNS tên `_msradc` trong domain của email người dùng. Client Remote Desktop đọc bản ghi này để biết URL feed.

- **Record type: TXT**, vì giá trị cần lưu là một chuỗi URL. A/CNAME/SRV chỉ trỏ tới địa chỉ hoặc dịch vụ, không chứa URL.
- **Value: `https://rdweb.wvd.microsoft.com/api/arm/feeddiscovery`**, là URL feed discovery của Azure Virtual Desktop (ARM). Các URL `/api/feeddiscovery` cũ hơn thuộc bản Classic.""", ["email"])

X(2, """Session host phải **domain join** vào managed domain litwareinc.com, nên VM phải phân giải được tên domain đó. Azure AD DS chạy 2 domain controller trong VNET1 và cũng chính là DNS server của domain.

Sau khi tạo Azure AD DS, bước bắt buộc là **cập nhật DNS servers của VNET1** trỏ về 2 IP của domain controller (portal có nút *Configure* để làm tự động). Nếu không, VM vẫn dùng Azure DNS mặc định và không tìm thấy domain.

- A: zone DNS của managed domain do Microsoft quản lý, không cần sửa trước.
- C: tên domain tùy chỉnh của tenant không liên quan tới việc join domain.
- D: cloud sync dùng cho AD on-premises, không cần cho Azure AD DS.""", ["aaddsdns", "aadds", "dnsvnet"])

X(3, """Theo bảng: Device1 chạy Windows 10 Home, Device2 chạy Windows 8.1 Pro, Device3 chạy Windows 10 IoT Enterprise.

Client Remote Desktop/Windows App cho Windows hỗ trợ **Windows 10, Windows 11 và Windows 10 IoT Enterprise** (mọi edition, kể cả Home). Windows 8.1 đã hết hỗ trợ, không cài được client mới để kết nối Azure Virtual Desktop.

Vì vậy chỉ **Device1 và Device3** dùng được Remote Desktop client.""", ["clients"])

X(4, """- **Remote Desktop client app**: có bản cho Windows/macOS (laptop), iOS/iPadOS và Android (tablet, phone). Vì vậy **cả ba loại thiết bị** đều dùng được.
- **Web client**: chạy trong trình duyệt HTML5 trên máy tính và tablet, nhưng Microsoft **không hỗ trợ web client trên điện thoại di động**. Vì vậy chỉ **tablet và laptop**.""", ["clients", "webclient"])

X(5, """Chọn dòng VM theo workload và yêu cầu premium storage (chữ **s** trong tên size nghĩa là hỗ trợ Premium SSD):

- **Pool1**: render đồ họa nặng, tính toán lớn, 10 người dùng pooled → cần GPU. **NVv3** là dòng GPU (NVIDIA Tesla M60) dành cho VDI/đồ họa và hỗ trợ premium storage.
- **Pool2**: Office 365 + Teams (gọi, họp) → workload đa dụng. **Dsv4** là dòng general purpose rẻ, có premium storage, đủ cho Office/Teams.

Các dòng khác như NC (GPU tính toán thuần, đắt) hoặc dòng không có "s" đều không tối ưu chi phí hoặc không có premium storage.""", ["vmsizes", "sizes", "gpu"])

X(6, """Bảng yêu cầu:
- Research: desktop **single-session**, 10 user.
- Engineering: desktop multi-session, **cần GPU**, 50 user.
- IT: desktop multi-session, không GPU, 50 user.
- Finance: **RemoteApp**, 10 user.

Một host pool chỉ dùng **một image/một cỡ VM**. Vì vậy:
1. Research cần pool riêng chạy Windows single-session (personal, hoặc pooled với image single-session).
2. Engineering cần pool riêng có VM GPU.
3. IT và Finance dùng chung **một pool multi-session không GPU**: một host pool có thể có cả application group Desktop (cho IT) và RemoteApp (cho Finance) khi gán cho các nhóm người dùng khác nhau.

→ Tối thiểu **3 host pool**.""", ["terms", "appgroups"])

X(7, """Lưu lượng Azure Virtual Desktop **không đi qua VPN site-to-site**: client kết nối ra Internet tới Azure Virtual Desktop Gateway/broker (dịch vụ PaaS, IP public của Microsoft) qua **HTTPS/TCP 443** theo cơ chế reverse connect. Session host trong VNet cũng không cần cổng vào nào.

Trong bảng QoS, **Rule3** (HTTP/HTTPS tới IP public của Azure và Microsoft 365) là rule chứa lưu lượng RDP đó. Tăng băng thông cho Rule3 sẽ cải thiện trải nghiệm.

- Rule1 (VPN về main office) và Rule2 (S2S VPN tới Azure) không mang lưu lượng của client tới AVD.
- Rule4 là Internet không phải Microsoft.""", ["netconn", "fqdn", "bandwidth"])

X(8, """Muốn thêm VM có sẵn vào host pool, trên VM phải cài **Azure Virtual Desktop Agent** và **Boot Loader**. Khi cài agent, bạn phải nhập **registration key (token)** của host pool. Token này được tạo trên host pool (Host pool → Registration key → Generate) và có thời hạn tối đa 27 ngày.

- A: resource provider Microsoft.DesktopVirtualization đã phải được đăng ký từ lúc tạo host pool.
- C và D không phải bước bắt buộc.""", ["addhost"])

X(9, """**Azure Virtual Desktop Experience Estimator** đo round-trip time (RTT) từ vị trí người dùng tới các region Azure và gợi ý region có độ trễ thấp nhất để đặt host pool.

- Traffic Manager: cân bằng DNS cho ứng dụng.
- Azure Monitor/Insights: theo dõi sau khi đã triển khai.
- Advisor: khuyến nghị cấu hình.

Ghi chú: Microsoft đã ngừng công cụ Experience Estimator. Hiện nay nên đo độ trễ thực tế bằng *Connection quality* trong Insights. Nhưng trong đề thi, đáp án vẫn là B.""", ["latency", "netconn"])

X(10, """Azure Compute Gallery (Shared Image Gallery) có sẵn tính năng **replication theo region** cho từng image version. Chỉ cần sửa image version mới nhất của Image1 trong SIG1 và **thêm South India vào danh sách target regions**. Image sẽ được nhân bản sang South India, và mọi version mới (thay đổi của Image1) cũng được replicate sang cả hai region.

- A: tạo gallery thứ hai và tự copy sẽ phải đồng bộ thủ công mỗi lần Image1 thay đổi.
- B, D: storage account/FSLogix không phải nơi lưu image để tạo session host.""", ["gallery", "imgver"])

X(11, """- **Research**: ứng dụng chỉ chạy trên **Windows Server**, nên session host là Windows Server (RDS). Khi đó quyền truy cập được cấp bằng **RDS CAL** (per user/device, có Software Assurance). License Windows 10/11 Enterprise không bao gồm quyền dùng Windows Server.
- **Finance**: chạy **Windows 10 Enterprise multi-session**. Người dùng cần license Windows Enterprise per-user: Microsoft 365 E3/E5/A3/F3/Business Premium hoặc **Windows Enterprise E3/E5**. Windows 10 Enterprise E3 là rẻ nhất trong các lựa chọn.

Máy người dùng đang chạy Windows 10 Pro không ảnh hưởng: license của AVD tính theo người dùng truy cập.""", ["license", "prereq"])

X(12, """Với 60.000 người dùng và yêu cầu **IOPS cao nhất, độ trễ thấp nhất**, Microsoft khuyến nghị **Azure NetApp Files** cho FSLogix profile container quy mô lớn. ANF cho độ trễ dưới mili-giây, hỗ trợ SMB và có các tier Standard/Premium/Ultra.

- Azure Files Standard (HDD) có hiệu năng thấp hơn nhiều.
- Blob Storage và Data Lake không phải SMB file share, FSLogix Profile Container không dùng trực tiếp được (Cloud Cache có thể dùng page blob, nhưng không đạt hiệu năng cao nhất).""", ["storefs", "anf", "anfsvc"])

X(13, """Người làm ở nhà không dùng VPN, nên họ kết nối thẳng tới Azure qua Internet và **không tốn băng thông của văn phòng**. Chỉ nửa số người còn lại (ở văn phòng) tính vào băng thông văn phòng → Azure:

- Light: 20/2 = 10 người × 1,5 Mbps = 15 Mbps
- Medium: 10/2 = 5 người × 3 Mbps = 15 Mbps
- Heavy: 10/2 = 5 người × 5 Mbps = 25 Mbps

Tổng = **55 Mbps**. Đáp án 110 Mbps là khi tính cả 40 người.""", ["bandwidth"])

X(14, """Session host join domain AD on-premises, nên phải dùng DNS của AD (Server1 on-prem, Server2 trong VNET1). Hai DNS server này đã forward ra DNS ngoài, nên phân giải được cả tên Internet/Azure.

- Đặt DNS ở **cấp VNET2** = Server2 và Server1: mọi VM trong VNET2 tự nhận cấu hình (ít công quản trị nhất). Có **2 server** nên vẫn hoạt động khi một server hỏng. Server2 (trong Azure, độ trễ thấp) để đầu tiên.
- B/D: Azure DNS không phân giải được domain AD nội bộ.
- C: cấu hình DNS trên từng VM tốn công và dễ sai khi thêm VM mới.""", ["dnsvnet", "peering"])

X(15, """Storage Spaces Direct (S2D) Scale-Out File Server yêu cầu các node tạo thành một **Windows Server Failover Cluster**. Vì vậy trên mỗi VM phải cài feature **Failover Clustering** (cùng File Server role).

Cluster 2 node cần một **witness** để giữ quorum khi một node hỏng. Trong Azure, cách ít công nhất là **Cloud Witness**, dùng một **Azure storage account**. Đó là thứ cần tạo.

Các lựa chọn như Network Load Balancing hay thêm availability set không giải quyết quorum/cluster.""", ["s2d"])

X(16, """Subscription đang dùng **40/50 vCPU** của region West US. Host pool mới dùng VM D8s_v3 (8 vCPU mỗi VM), cần nhiều hơn 10 vCPU còn trống, nên triển khai sẽ thất bại do vượt **quota vCPU**.

Cách đúng là **gửi support request tăng quota (Service and subscription limits)**.

- Lock không cấp thêm quota.
- Stop/deallocate một VM giải phóng vCPU nhưng làm gián đoạn pool hiện tại và không đủ.
- Đổi sang D4s_v3 làm thay đổi yêu cầu thiết kế, và tổng vCPU vẫn có thể vượt hạn mức.""", ["quota"])

X(17, """Để dùng **Windows 10/11 Enterprise multi-session** trên AVD, mỗi người dùng cần một license đủ điều kiện: Microsoft 365 E3/E5/A3/A5/F3/Business Premium hoặc **Windows Enterprise E3/E5** (hoặc Windows VDA E3/E5).

Office 365 E1/E3 **không có** quyền Windows, nên phải mua thêm. Rẻ nhất là **Windows 10 Enterprise E3**. Microsoft 365 E5 đắt hơn nhiều. RDS CAL chỉ dùng khi session host chạy Windows Server.""", ["license"])

X(18, """Tạo image trong Azure Compute Gallery qua portal theo đúng thứ tự phân cấp:

1. **Tạo Azure Compute Gallery** (container chứa image).
2. **Tạo image definition**: khai báo OS, generalized/specialized, Gen1/Gen2, publisher/offer/SKU.
3. **Tạo image version** từ VM1 đã generalize (sysprep + deallocate). Đây là bản dùng để tạo VM mới.

Không cần tạo managed image hay snapshot trung gian.""", ["gallery", "imgver"])

X(19, """Khi tạo VM từ image definition mà không chỉ định version, Azure dùng **version cao nhất không bị đánh dấu "Exclude from latest"**.

Hiện tại 1.2.0 là cao nhất. Bật **Exclude from latest** cho **1.2.0** thì 1.1.0 trở thành "latest" và được dùng mặc định.

- Exclude 1.0.0 không thay đổi gì.
- Lock và tag không ảnh hưởng việc chọn version.""", ["imgver", "gallery"])

X(20, """Trong Conditional Access:

- **Grant controls** quyết định điều kiện để cấp quyền truy cập: *Require multifactor authentication*, require compliant device… → **Policy1** (bắt MFA cho Group1).
- **Session controls** điều khiển phiên sau khi đăng nhập, trong đó có **Sign-in frequency** (bắt xác thực lại sau N giờ) → **Policy2** đặt sign-in frequency = 8 giờ.

Assignments (users/apps/conditions) chỉ xác định phạm vi áp dụng, không đặt MFA hay thời gian phiên.""", ["ca", "califetime", "cagrant"])

X(21, """- **Share1**: phải lưu trên **SSD** → chỉ có **Premium file shares** (tài khoản loại *FileStorage*). Premium có dung lượng tối thiểu 100 GiB, khớp với "ít nhất 100 GB".
- **Share2**: cần chuyển giữa tier **Transaction optimized** và **Cool**, lưu trên HDD → **Standard general-purpose v2**. Chỉ file share standard trên GPv2 mới có các tier Transaction optimized/Hot/Cool.

Tài khoản BlockBlobStorage hay GPv1 không đáp ứng (GPv1 không có tier Cool cho file share).""", ["files", "filestiers"])

X(22, """Trình tự tạo Azure NetApp Files cho FSLogix:

1. **Tạo NetApp account** (resource cấp cao nhất, theo region).
2. **Tạo capacity pool** (chọn service level và dung lượng).
3. **Tạo Active Directory connection**: volume SMB phải join vào AD DS. Ở đây domain on-premises đã sync với Azure AD, nên kết nối tới AD DS mà session host đang join.
4. **Tạo SMB volume** cho profile.

Bước 2 và 3 có thể đổi chỗ cho nhau (đề nói có nhiều thứ tự đúng), nhưng account phải có trước và volume SMB phải tạo cuối.""", ["anf", "anfquick", "anfsmb"])

X(23, """Các họ VM Azure:

- **F-series**: compute optimized, tỉ lệ **CPU/RAM cao** → HostPool1.
- **E-series**: memory optimized, tỉ lệ **RAM/CPU cao** → HostPool2.
- **N-series**: có **GPU** (NV cho đồ họa/VDI) → HostPool3 render đồ họa, dựng video.

(D-series là general purpose, cân bằng CPU/RAM.)""", ["sizes", "vmsizes"])

X(24, """Case Litware yêu cầu người dùng phải **xác thực lại sau một khoảng thời gian** khi dùng AVD.

- **Cloud apps**: chọn **Windows Virtual Desktop** (app ID 9cdead84-…, tên mới là *Azure Virtual Desktop*). Đây là app mà client xác thực khi lấy feed và kết nối.
- **Session controls**: **Sign-in frequency** để đặt chu kỳ xác thực lại.

"Microsoft Remote Desktop" và "Windows Sign-In" chỉ dùng khi có SSO/Microsoft Entra join; Persistent browser session không ép xác thực lại.""", ["ca", "califetime"])

X(25, """- **Pooled**: nhiều người dùng chia sẻ 10 session host multi-session (25 kết nối). Personal là 1 người/1 VM.
- **Breadth-first**: phân phối phiên mới tới host đang có **ít phiên nhất**, nên phiên được **chia đều** trên các host.

Depth-first thì dồn đầy một host tới max session limit rồi mới sang host khác (hợp khi muốn tiết kiệm chi phí, không chia đều).""", ["lb", "terms"])

X(26, """**Không đạt.** RDP Properties của host pool chỉ điều khiển trải nghiệm phiên RDP: redirect ổ đĩa/clipboard/máy in, đa màn hình, audio… Chúng không lọc được lưu lượng mạng từ session host ra Internet.

Muốn chặn Internet nhưng vẫn cho phép các endpoint bắt buộc của AVD/Microsoft, phải dùng **NSG với service tag** hoặc **Azure Firewall** (FQDN tag *WindowsVirtualDesktop*).""", ["rdp", "fwavd"])

X(27, """FSLogix lưu profile container (VHD/VHDX) trên **SMB file share**. Với Azure Files, đường dẫn là UNC theo dạng `\\\\<storageaccount>.file.core.windows.net\\<share>`, tức **`\\\\store1.file.core.windows.net\\profiles`**. Giá trị này đặt vào registry `VHDLocations`.

- `blob.core.windows.net` là endpoint Blob, không phải SMB.
- Các dạng `https://` là REST URL, FSLogix Profile Container không dùng.""", ["fsfiles", "fsreg"])

X(28, """- Các host có **Active sessions** 11, 13, 15, tức nhiều phiên trên một host, nên đây là host pool **pooled** (personal tối đa 1 người/host).
- Host nhận phiên mới phải: Available, **Drain mode = Off** và **chưa đạt max session limit 15**.
  - WVD-0 (11 phiên), WVD-1 (0 phiên), WVD-6 (13 phiên): đạt.
  - WVD-2 và WVD-5 đang bật drain mode.
  - WVD-3 đã đủ 15 phiên.
  - WVD-4 Unavailable.

→ **WVD-0, WVD-1 và WVD-6**.""", ["drain", "lb"])

X(29, """Theo hướng dẫn *Add language packs to a Windows multi-session image* của Microsoft, **trước khi** cài language pack phải **tắt scheduled task "Pre-staged app cleanup"**. Task này sẽ dọn các appx đã pre-stage, làm modern app (Store app) mất các gói ngôn ngữ đã cài.

Lệnh:

`Disable-ScheduledTask -TaskPath "\\Microsoft\\Windows\\AppxDeploymentClient\\" -TaskName "Pre-staged app cleanup"`

Sau đó mới cài language pack và Local Experience Pack, cập nhật inbox apps, sysprep và capture image.""", ["lang"])

X(30, """Ổ D: trên Azure VM là **Temporary Storage** (đĩa tạm) và đang chứa **pagefile.sys**. Muốn trả chữ D cho đĩa dữ liệu mới mà vẫn giữ hiệu năng (pagefile trên đĩa tạm SSD cục bộ), làm theo thứ tự trong tài liệu *Change the drive letter of the temporary disk*:

1. **Chuyển page file sang ổ C** (tạm thời), rồi khởi động lại.
2. **Đổi chữ ổ của Temporary Storage** (ví dụ thành T:).
3. **Thêm đĩa mới và gán chữ D**.
4. **Chuyển page file về lại Temporary Storage** để giữ hiệu năng như trước.

Không được mark Temporary Storage là Active hay để pagefile trên System Reserved.""", ["tempdrive"], warn="File gốc ghi bước 1 là \"Move the page file to Temporary Storage\". Theo tài liệu Microsoft, bước 1 đúng phải là chuyển page file sang ổ C, nên web đã chấm theo thứ tự này.")

X(31, """Muốn mỗi VM tạo từ image có **tên máy và SID riêng**, image phải được **generalize** bằng **Sysprep** (`sysprep /generalize /oobe /shutdown`). Sysprep xóa thông tin riêng của máy (SID, tên máy, driver cache…). Image ở trạng thái generalized sẽ tạo được VM mới với tên/SID mới.

- Đổi tên máy (set computername / Rename-Computer) không xóa SID.
- Autopilot Reset dùng cho thiết bị vật lý do Intune quản lý.""", ["sysprep", "customimage"])

X(32, """Theo bảng: Image1 (West US, Generalized), Image2 (West US, Specialized), Image3 (West Europe, Generalized), Image4 (West Europe, Specialized).

- Session host AVD phải được tạo từ image **generalized** để agent đăng ký và domain join như VM mới. Image specialized giữ nguyên tên/SID của máy gốc.
- Image version phải **có replica ở region của host pool (West US)**. Image3 chỉ ở West Europe nên không chọn được khi chưa replicate.

→ **Chỉ Image1.**""", ["imgver", "gallery"])

X(33, """Dữ kiện: VM1 ở West Europe, VM2 ở East US, VM3 ở West US. SharedGallery1 ở West Europe, còn image definition Image1 được tạo ở **East US**.

Khi tạo **image version** từ đĩa OS (hoặc VM/managed image), nguồn phải **nằm cùng region với image version/definition** được tạo. Sau đó mới replicate sang region khác.

- VM1 (West Europe): **No**, khác region với Image1 (East US).
- VM2 (East US): **Yes**, cùng region.
- VM3 (West US): **No**, khác region.""", ["imgver"])

X(34, """Sau khi đăng ký resource provider Microsoft.NetApp:

1. **Tạo NetApp account.**
2. **Tạo capacity pool.**
3. **Cấu hình Active Directory connection** (để volume SMB join domain).
4. **Tạo volume** (SMB) cho FSLogix.

Bước 2 và 3 có thể đổi chỗ. Không cần tạo storage account hay file share của Azure Files.""", ["anf", "anfquick"])

X(35, """**Đạt.** NSG gắn vào subnet của session host lọc được lưu lượng **outbound**. Bạn tạo rule cho phép các **service tag** cần cho AVD (WindowsVirtualDesktop, AzureCloud, AzureMonitor, AzureFrontDoor.Frontend…; danh sách theo trang *Required FQDNs and endpoints*), rồi một rule **Deny** tới service tag **Internet** với priority thấp hơn.

Như vậy người dùng không ra Internet được, còn session host vẫn kết nối được dịch vụ Microsoft. (Azure Firewall với FQDN tag là cách linh hoạt hơn, nhưng NSG đáp ứng yêu cầu đề.)""", ["nsg", "servicetags", "fqdn"])

X(36, """**Không đạt.** Address space chỉ định dải IP private của VNet. Nó không quyết định lưu lượng có ra Internet hay không, vì Azure vẫn có default route 0.0.0.0/0 ra Internet.

Muốn lọc phải dùng **NSG**, **Azure Firewall** hoặc **UDR** đẩy qua firewall.""", ["nsg", "fwavd"])

X(37, """**Không đạt.** Sửa IP configuration (IP private/public của NIC) trên từng session host không chặn được outbound Internet: VM không có public IP vẫn ra Internet qua default outbound/SNAT. Cách này cũng làm hỏng kết nối tới dịch vụ Microsoft nếu cấu hình sai, và tốn công.

Cách đúng là **NSG rule với service tag** hoặc **Azure Firewall**.""", ["nsg", "fwavd"])

X(38, """Để xác định nhanh nguyên nhân *chậm cập nhật màn hình* nằm ở server, mạng hay client, Microsoft hướng dẫn mở **Performance Monitor ngay trong phiên** và xem các counter **RemoteFX Graphics(*)\\Frames Skipped/Second**:

- *(Insufficient Server Resources)*: thiếu tài nguyên session host.
- *(Insufficient Network Resources)*: thiếu băng thông mạng.
- *(Insufficient Client Resources)*: máy client yếu.

Counter nào cao thì nguyên nhân nằm ở đó.

- Experience Estimator chỉ đo độ trễ tới region.
- Get-AzWvdUserSession chỉ liệt kê phiên.
- Lệnh Log Analytics usage không liên quan.""", ["remotefx"])

X(39, """Để tạo volume Azure NetApp Files cho profile:

1. **Đăng ký NetApp Resource Provider** (Microsoft.NetApp) cho subscription.
2. **Tạo Azure NetApp Files account.**
3. **Tạo capacity pool.**
4. **Tạo volume/file share** (SMB) trong capacity pool.

(Delegate subnet cho Microsoft.NetApp/volumes và AD connection là các bước phụ khi tạo volume SMB. Đề chỉ yêu cầu 4 bước chính theo thứ tự.)""", ["anf", "anfquick"])

X(40, """Session host được join vào managed domain aaddscontoso.com bằng tài khoản Admin1. Tài khoản dùng để join phải là thành viên nhóm **AAD DC Administrators** (hoặc có quyền join máy vào OU *AADDC Computers*). Nhóm này được tạo trong tenant contoso.com khi bật Azure AD DS. Vì vậy cần **thêm Admin1 vào AAD DC Administrators**.

Ngoài ra, nếu Admin1 là tài khoản **cloud-only** đã tồn tại từ trước khi bật Azure AD DS, thì phải **đổi mật khẩu** để Microsoft Entra ID sinh password hash (NTLM/Kerberos) đồng bộ xuống managed domain. Nếu không, Admin1 không đăng nhập được vào domain.

- B: role Cloud device administrator chỉ quản lý thiết bị trong Entra ID.
- C: license M365 không liên quan đến domain join.""", ["aaddsadmin", "aaddspwd"], warn="Đáp án D (đổi mật khẩu Admin1) cũng là bước bắt buộc với tài khoản cloud-only có từ trước. Nhiều người trên diễn đàn chọn D. File gốc chọn A.")
