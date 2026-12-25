# Lời giải Q276–Q305

X(276, """FSLogix Profile/Office Container cần **Azure file share (SMB)**, nên nên đặt **cùng region** với host pool (East US) để có độ trễ thấp:

- storage1 (StorageV2, East US): có Azure Files → dùng được.
- storage2 (FileStorage, East US): Premium file shares → dùng được.
- storage3 (BlockBlobStorage): không có file share.
- storage4 (StorageV2, **West US**): khác region. Microsoft khuyến nghị storage cùng region với session host để tránh độ trễ khi đăng nhập.

→ **storage1 và storage2.**""", ["storefs", "files"])

X(277, """Session host mới phải **join domain contoso.com** (AD DS on-prem, kết nối qua VPN01). Muốn VM tìm được domain controller, **DNS servers của VNet01** phải trỏ tới DNS của AD (DC on-prem hoặc DC trong Azure). Cấu hình ở cấp VNet là ít công nhất.

RDP Properties, subnet và cấu hình VPN đã có không giúp phân giải tên domain.""", ["dnsvnet"])

X(278, """Thêm Host3 (VM đã có) vào Pool1: trước hết **tạo registration key** cho Pool1, sau đó cài AVD Agent + Boot Loader trên Host3 với key đó.

Scaling plan, chứng chỉ hay deallocate các host cũ không cần.""", ["addhost"])

X(279, """Exhibit: Host1 có **3** phiên, Host2 có **2** phiên, Host3 đang **Shutdown**. Max session limit = 5, breadth-first, Start VM on Connect = Yes.

Start VM on Connect chỉ bật một VM khi **không còn host đang chạy nào có chỗ trống**. Còn trống: Host1 2 chỗ + Host2 3 chỗ = **5 người** nữa vẫn vào được host đang chạy. Người thứ **6** mới làm Host3 khởi động.

→ **6** người dùng thêm.""", ["startvm", "lb"], warn="File gốc chọn 5 (C). Sau 5 người nữa hai host mới đầy, và chỉ người thứ 6 mới kích hoạt Start VM on Connect cho Host3. Web chấm theo D.", ans=["D"])

X(280, """- **Chuẩn bị VM1**: generalize bằng **`sysprep /generalize /oobe /shutdown /mode:vm`**. `/mode:vm` dành cho VM, bỏ qua bước nhận diện phần cứng. `/shutdown` để VM tắt sẵn cho bước capture. `/audit` không generalize.
- **Capture và chia sẻ**: VM1 là **Trusted launch** (Gen2). Image definition IMG2 có security type **Standard** và IMG1 là Gen1. Image version từ VM Trusted launch phải thuộc definition có security type **TrustedLaunch**. Vì vậy phải **tạo image definition mới** (Gen2, Trusted launch) rồi capture VM1 thành version 0.0.1.""", ["sysprep", "imgver"], warn="File gốc chọn \"Create a new image version 0.0.3 on IMG2\". IMG2 có security type Standard, mà Azure Compute Gallery yêu cầu VM Trusted launch phải dùng image definition Trusted launch. Web chấm theo \"Create a new image definition…\".")

X(281, """Trên VM Host1, chọn **Capture** để tạo image vào Compute Gallery. Muốn mỗi session host mới có **tên máy riêng**, image phải ở trạng thái **Generalized** (đã Sysprep). Specialized giữ nguyên tên và SID.

Hibernate và Stop không tạo image.""", ["imgver", "sysprep"])

X(282, """Azure Bastion kết nối được tới VM trong **VNet được peering** (kể cả global peering khác region). VNet1, VNet2 và VNet3 đã peering với nhau, nên **chỉ cần 1 Bastion** (SKU Standard trở lên để kết nối qua peering một cách đầy đủ) là chi phí thấp nhất.""", ["security", "peering"])

X(283, """Session host **Microsoft Entra joined** truy cập Azure Files bằng **Microsoft Entra Kerberos**. Tính năng này hỗ trợ:
- Windows 11 Enterprise single/multi-session;
- Windows 10 Enterprise single/multi-session (bản 2004+ có bản cập nhật);
- **Windows Server 2022** (có bản cập nhật).

**Windows Server 2019 không được hỗ trợ.**

→ **Pool1, Pool2, Pool3.**""", ["fileskerb"], warn="File gốc chọn E (cả 4 pool). Theo Microsoft Learn, Entra Kerberos cho Azure Files không hỗ trợ Windows Server 2019. Web chấm theo D.", ans=["D"])

X(284, """Để cấu hình quyền NTFS (directory/file-level), Microsoft hướng dẫn mount share bằng **storage account key** (quyền superuser):

`net use F: \\\\storage1.file.core.windows.net\\share1 /user:localhost\\storage1 <key1>`

Bản cũ ghi `/user:Azure\\storage1`. User là **tên storage account (storage1)**, mật khẩu là **access key (key1)**. SAS và Subscription ID không dùng cho SMB.""", ["filesperm"])

X(285, """Trên màn hình *Add virtual machines*, các thuộc tính của **host pool** như load balancing algorithm hay max session limit **vẫn sửa được** (trong Properties của host pool). Theo đáp án, đó là **Load balancing algorithm**.

Muốn truy cập trực tiếp từ Internet vào VM (không qua AVD) thì phải cấu hình **public inbound ports** (cùng public IP) ở phần networking của VM.

Lưu ý: người dùng AVD **không** cần cổng inbound, vì AVD dùng reverse connect.""", ["hostpool", "netconn"], warn="Ô đầu lấy theo file gốc. Khi thêm VM vào host pool đã có, các mục của host pool như load balancing chỉ hiện để xem, còn vị trí VM thì chọn được. Vì vậy \"Virtual machine location\" có thể mới là đáp án đúng.")

X(286, """Yêu cầu upload đĩa lên Azure:
- định dạng **VHD** (không phải VHDX);
- loại **fixed size** (không dynamic/differencing);
- kích thước căn theo MB.

Vì vậy: **đổi sang fixed** và **đổi sang VHD** (`Convert-VHD -VHDType Fixed`).

VHD Gen1 tối đa 2 TB cho OS disk, nên không cần giảm. Không cần đổi sang Gen2.""", ["customimage"])

X(287, """- **User1 → Host1 (Windows 11 Enterprise multi-session)**: cần license per-user có quyền Windows Enterprise, tức **Microsoft 365 E5** (hoặc E3/Windows E3).
- **User2 → Host2 (Windows Server)**: session host Windows Server cần **RDS CAL** (per user/device, có SA hoặc subscription).

Per-user access pricing chỉ dành cho người dùng **ngoài** tổ chức. Windows 365 là sản phẩm khác.""", ["license"])

X(288, """Host join **Microsoft Entra Domain Services**:

1. **Bật identity source = Microsoft Entra Domain Services** cho Azure Files (storage1/share1).
2. **Gán role *Storage File Data SMB Share Contributor*** cho người dùng và cấp quyền NTFS cho thư mục.
3. **Đặt registry FSLogix** trên session host (Enabled = 1, VHDLocations = `\\\\storage1.file.core.windows.net\\share1`).

Role Reader chỉ đọc, không đủ cho profile.""", ["filesaadds", "fsperm", "fsreg"])

X(289, """Client trên Linux (và các thiết bị không join Entra) kết nối tới session host **Microsoft Entra joined** mà không dùng SSO: thêm **custom RDP property `targetisaadjoined:i:1`**. Client sẽ dùng xác thực username/password thay cho NLA/PKU2U.

Các thuộc tính còn lại điều khiển CredSSP và kiểm tra server, không giải quyết việc đăng nhập Entra.""", ["entrajoin", "rdp"])

X(290, """Load balancing algorithm (breadth-/depth-first) chỉ áp dụng cho host pool **Pooled**: **Pool1** và **Pool4**.

Pool2 và Pool3 là **personal** (kể cả khi OS là multi-session), dùng assignment automatic/direct thay cho load balancing.""", ["lb"])

X(291, """Windows Server muốn làm session host cho nhiều người dùng phải cài role service **Remote Desktop Session Host** trước (Install-WindowsFeature RDS-RD-Server).

Khi cài **AVD Agent**, nhập **registration key** (token) của Pool1.""", ["addhost"])

X(292, """Dùng OneDrive trong **RemoteApp**:

- **Cài OneDrive** (per-machine) trên **session host**.
- **Cấu hình registry** trên **session host**: `HKLM\\Software\\Microsoft\\Windows\\CurrentVersion\\Run\\OneDrive` = `"C:\\Program Files\\Microsoft OneDrive\\OneDrive.exe" /background`. OneDrive tự chạy khi phiên RemoteApp mở.

Không cần làm gì trên máy client.""", ["publishapps"])

X(293, """Bộ câu: Admin1 phải **gán Scaling1 cho Pool1**. Việc gán cần quyền **ghi trên host pool và scaling plan** của **Admin1**.

Giải pháp gán **Owner cho service principal Azure Virtual Desktop** không đổi quyền của Admin1. Service principal chỉ cần role Power On Off Contributor để scaling plan bật/tắt VM → **No**.""", ["scaling", "rbac"])

X(294, """Gán **Owner trên Sub1 cho Admin1**: Owner có mọi quyền, bao gồm sửa host pool và scaling plan, nên **gán Scaling1 cho Pool1 được** → **Yes**.

Theo least privilege, *Desktop Virtualization Contributor* cũng đủ.""", ["scaling", "rbacbuiltin"])

X(295, """Gán **User Access Administrator** cho Admin1: role này chỉ cho phép **quản lý quyền truy cập** (tạo role assignment), không có quyền ghi lên host pool hay scaling plan → **No**.""", ["rbacbuiltin"])

X(296, """Session host join AD DS → profile cần **Azure file share** có AD DS authentication:
- **storage1** (Standard GPv2): có Azure Files.
- **storage4** (Premium **File shares**): có Azure Files.

storage2 (page blobs) và storage3 (block blobs) không có file share.""", ["storefs", "filesad"])

X(297, """Gán User Access Administrator cho **service principal AVD**: không ảnh hưởng quyền của **Admin1** → **No**.""", ["rbacbuiltin", "scaling"])

X(298, """Triển khai Bicep bằng Azure CLI:

1. `az bicep build --file AVD.bicep`: biên dịch sang ARM JSON. Bước này không bắt buộc vì CLI tự biên dịch, nhưng đề đưa vào thứ tự.
2. `az group create`: tạo resource group.
3. `az deployment group create --resource-group RG --template-file AVD.bicep`: triển khai.""", ["hostpool"])

X(299, """**Start VM on Connect** là thuộc tính của **host pool** (Pool1 → Properties). Nó áp dụng cho mọi session host trong pool. Không bật riêng trên từng VM hay trên workspace.""", ["startvm"])

X(300, """Kết nối RemoteApp tới session host **Microsoft Entra joined** từ **macOS** (không join Entra) bằng thông tin đăng nhập Entra, không SSO: thêm **`targetisaadjoined:i:1`**.

`enablerdsaadauth:i:1` bật **Microsoft Entra authentication/SSO**, cũng dùng được trên các client mới. Nhưng với đề này (và client macOS cũ), đáp án là targetisaadjoined.""", ["entrajoin", "sso"])

X(301, """**Custom image template** của AVD chạy trên **Azure VM Image Builder**. Template cần một **user-assigned managed identity** có quyền (custom role) tạo image trong resource group/gallery. Identity này phải được tạo trước.

Automation account, FSLogix và workbook không liên quan.""", ["imagebuilder", "customimage"])

X(302, """Dùng **custom image template** của AVD (có sẵn script tích hợp: *Time zone redirection*, *Disable Storage Sense*…) để ít công nhất:

1. **Tạo Azure Compute Gallery.**
2. **Tạo VM image definition** (đích để lưu image).
3. **Tạo custom image template**: chọn image nguồn, đích là definition vừa tạo, thêm các bước tùy chỉnh có sẵn.
4. **Build custom image** (Start build).""", ["imagebuilder", "gallery"])

X(303, """Đáp án gốc: **multiple monitors → Remote Desktop app**, **camera redirection → Remote Desktop Connection (mstsc)**.

Thực tế: **Windows App** và **Remote Desktop client cho Windows (MSRDC)** hỗ trợ cả đa màn hình lẫn camera redirection khi kết nối AVD. Remote Desktop Connection (mstsc) hỗ trợ camera redirection khi RDP trực tiếp tới IP private của host (đề nhấn mạnh deployment chỉ dùng IP private). Nó không phải client chính thức của AVD.""", ["clients"], warn="Đáp án gốc khó khớp với tài liệu hiện tại. Theo Microsoft Learn, Windows App và Remote Desktop client hỗ trợ cả đa màn hình lẫn camera redirection. Nên đọc trang so sánh tính năng các client.")

X(304, """**Đạt.** **Private endpoint** cho storage1 (sub-resource *file*) cấp một IP private trong VNet1. Session host truy cập share1 qua IP đó, lưu lượng đi trên **backbone Microsoft**. Cần cấu hình private DNS zone `privatelink.file.core.windows.net`.""", ["filespe"])

X(305, """**Không đạt.** Route table (UDR) chỉ đổi next hop. Bản thân nó không tạo đường riêng tới storage, và lưu lượng vẫn tới endpoint **public** của storage1.

Dùng **private endpoint** hoặc **service endpoint**.""", ["filespe", "udr"])
