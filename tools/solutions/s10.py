# Lời giải Q343–Q364: các câu chỉ có trong bản đề 365 câu (tools/extra/questions.json)

X(343, """**Confidential VM** mã hóa cả bộ nhớ đang dùng bằng phần cứng, hợp với dữ liệu PII. Tính chất này được quyết định **lúc tạo VM**. Microsoft Learn ghi rõ: không chuyển được một VM thường thành confidential VM, phải tạo confidential VM ngay từ đầu.

→ **Tạo VM mới** (chọn security type *Confidential virtual machines*) rồi cài App1 lên đó.""",
  ["cvm", "security"], ans=["B"],
  warn="File gốc chọn C (bật File Integrity Monitoring trên VM1). FIM chỉ theo dõi thay đổi của file, không biến VM1 thành confidential VM. Web chấm theo B, đúng với FAQ của Microsoft.")

X(344, """FSLogix mặc định truy cập share **bằng danh tính của người dùng** (`AccessNetworkAsComputerObject = 0`). Quyền trên share được cấp cho **người dùng Microsoft Entra**, còn bản thân session host **không cần quyền nào** trên account1. Đó là cách cấp ít quyền nhất cho từng session host.

Bẫy là *managed identity*. Azure Files có hỗ trợ VM dùng managed identity, nhưng theo Learn thì bắt buộc gán role **Storage File Data SMB MI Admin**, tức quyền quản trị trên mọi file, và chưa hỗ trợ phân quyền riêng ở mức file.""",
  ["fsreg", "fsperm", "filesmi"])

X(345, """Ba phần của policy:
- **Target resources: All resources**. Trong ba lựa chọn, chỉ mục này bao gồm ứng dụng Azure Virtual Desktop.
- **Conditions: Client apps**, chọn **Browser** để policy chỉ áp cho web client.
- **Grant: Require multifactor authentication**. Microsoft Authenticator là một phương thức MFA.

Câu này gần giống Q101. Khác ở chỗ *Cloud apps* đổi tên thành *All resources*, và ô Grant không còn *Require authentication strength*.""",
  ["ca", "cadevice", "cagrant"],
  warn="File gốc chỉ ghi chữ \"Require authentication strength\", nhưng lựa chọn này không có trong ô Grant. Web chấm theo hướng dẫn của Microsoft Learn và đáp án của Q101.")

X(346, """Hai tính năng cần gán role cho service principal **Azure Virtual Desktop**:
- **Autoscale**: AVD tự bật và tắt VM, cần **Desktop Virtualization Power On Off Contributor**.
- **App attach**: khi image đặt trên Azure Files và session host là Entra-joined, AVD cần role **Reader and Data Access** để đọc storage account.

*Start VM on Connect* cũng cần, nhưng không có trong các lựa chọn.""", ["sproles", "msixappattach", "scaling"])

X(347, """- **msixmgr.exe** giải nén gói MSIX vào một image đĩa để app attach mount.
- **CIM** cho hiệu năng tốt nhất, nhất là trên Windows 11: tốn ít CPU và bộ nhớ hơn, gắn và gỡ nhanh hơn VHD/VHDX.

App attach hỗ trợ CIM, VHDX và VHD. Microsoft khuyên dùng CIM và không khuyên dùng VHD.""", ["msixcim", "msix"])

X(348, """Bảng thiết bị: tablet Windows 11 Pro, điện thoại Android, laptop macOS.

- **Windows App** có bản cho Windows, macOS, iOS/iPadOS và Android → **cả ba thiết bị**.
- **Remote Desktop web client** chỉ hỗ trợ trình duyệt trên máy chạy Windows, macOS, ChromeOS hoặc Linux. Learn ghi: thiết bị di động chưa được hỗ trợ → **tablet Windows và laptop**.

Câu này là bản mới của Q4, đổi *Remote Desktop client app* thành *Windows app*.""", ["windowsapp", "webrds"],
  warn="File gốc chọn \"Tablet, phone, and laptop\" cho cả ô web client. Lựa chọn đó trái với Microsoft Learn và với đáp án của Q4. Web chấm ô 2 là Tablet and laptop only.")

X(349, """App1 đã cài sẵn trong image nên **có trên cả hai host**. User1 chỉ được mở App1 khi vào Host1, vậy cần **ẩn App1 trên Host2**.

App Masking chạy theo từng máy: file rule nằm trong `C:\\Program Files\\FSLogix\\Apps\\Rules` của máy nào thì chỉ có tác dụng trên máy đó. → Tạo Application Rule Set ẩn App1 **trên Host2**.""", ["fsapprule"])

X(350, """App attach cần ứng dụng ở dạng gói **MSIX**. **MSIX Packaging Tool** theo dõi quá trình cài đặt, ghi lại các file và khóa registry mà bộ cài tạo ra, rồi đóng thành gói. *MSIX Packaging Tool Environment* là máy ảo có sẵn công cụ này trong Hyper-V Quick Create.

Sau đó mới dùng **msixmgr.exe** giải nén gói vào image CIM hoặc VHDX (Q347).""", ["msix", "msixcim"])

X(351, """Người dùng chỉ có **Microsoft 365 Apps for business**, gói này chỉ có Office, **không có quyền dùng Windows** trên AVD. Session host chạy **Windows 11**, nên cần license thuộc nhóm Windows client.

Trong các lựa chọn, **Windows 11 Enterprise E3** bổ sung đúng phần còn thiếu. *Microsoft 365 F3* cũng có quyền dùng AVD, nhưng là cả một bộ gồm thêm Office và Intune, nên thừa so với yêu cầu.""", ["license"])

X(352, """`Update-AzWvdSessionHost` sửa thuộc tính của **một session host**, trong đó có `-AssignedUser` để gán personal desktop cho người dùng:

`Update-AzWvdSessionHost -HostPoolName Pool1 -Name Host1 -ResourceGroupName RG1 -AssignedUser user1@contoso.com`

Các lệnh `...HostPool` chỉ sửa thuộc tính chung của cả pool.""", ["assignpersonal"])

X(353, """Cần **5 phiên đồng thời trên một máy**, nên OS phải là loại **multi-session**. Có hai loại như vậy: Windows Server và Windows 11 Enterprise multi-session.

**Windows 11 Enterprise multi-session** dùng được với license Windows/Microsoft 365 của người dùng. **Windows Server** phải mua thêm **RDS CAL**. → Chọn Windows 11 Enterprise multi-session để giảm chi phí license.""", ["license", "terms"])

X(354, """- **User1** đã có *Desktop Virtualization Application Group Contributor*. Role này quản lý được app group nhưng **không gán được người dùng**. Learn ghi rõ: muốn gán người dùng thì cần thêm **User Access Administrator**.
- **User2** cần đăng xuất các phiên đã ngắt kết nối. **Desktop Virtualization User Session Operator** cho phép gửi tin nhắn, ngắt kết nối và đăng xuất người dùng, không kèm quyền quản lý host pool hay session host.""", ["rbac"],
  warn="Đáp án chữ của file gốc không khớp Answer area: role ghi cho User1 là role User1 đã có, còn role ghi cho User2 (Desktop Virtualization Contributor) không nằm trong danh sách. Web chấm theo mô tả role trên Microsoft Learn.")

X(355, """Đăng nhập chậm vì mỗi lần đăng nhập, FSLogix phải mở file profile trên share. Hiện share nằm trên storage account **standard** (ổ HDD).

- **Tạo lại share1 trên Azure Files Premium** (SSD): độ trễ thấp, IOPS cao, vẫn là dịch vụ PaaS nên ít công quản trị.
- **SMB Multichannel**: client mở nhiều kết nối song song tới share, tăng băng thông và IOPS. Tính năng này **chỉ có trên share SSD**, nên đi cùng bước trên.""", ["filesperf", "smbperf", "files"],
  warn="File gốc chọn \"Azure Files identity-based authentication\" cho ô 2. Đó là cách xác thực, không làm đăng nhập nhanh hơn. Microsoft Learn khuyên bật SMB Multichannel cho share premium khi cần tăng hiệu năng, nên web chấm theo SMB Multichannel. Nếu gặp câu này khi thi, hãy đọc kỹ yêu cầu của đề.")

X(356, """**Active-active, chỉ một workspace** trong client → dùng **một host pool có session host ở cả hai region**. Người dùng vẫn thấy một workspace và một desktop, còn AVD đưa phiên vào host đang chạy ở region nào cũng được.

- Tạo **năm VM ở North Europe**.
- Thêm chúng vào **Pool1**.

Learn mô tả cách này là dùng được trong tình huống riêng, và nêu hạn chế: với pool Pooled thì không ép được người dùng vào region gần họ. Nếu đề không giới hạn số workspace thì mô hình thường dùng là **mỗi region một host pool** (Q312).""", ["bcdrarch", "addhost"])

X(357, """QoS của AVD gắn thẻ DSCP cho gói **UDP**. Learn ghi: QoS **không hỗ trợ** đường reverse connect mặc định, nên phải bật **RDP Shortpath for managed networks** trước.

Câu này gần giống Q256, chỉ đổi Windows 10 thành Windows 11 và thay một lựa chọn sai.""", ["qos", "shortpath"])

X(358, """Người dùng luôn vào **đúng một máy** → **personal host pool**. AVD gán cố định mỗi người một session host, có thể gán tự động ở lần đăng nhập đầu (*Automatic*) nên ít công quản trị.

Pool Pooled chia phiên theo load balancing, nên mỗi lần có thể vào một máy khác.""", ["assignpersonal", "terms"])

X(359, """Loại trước các tài khoản **không có Azure Files**, rồi chọn cái rẻ nhất:
- **storageacc1**: StorageV2 **Premium** → chỉ có page blob.
- **storageacc4**: BlockBlobStorage → chỉ có blob.
- **storageacc3**: FileStorage Premium → có Azure Files, nhưng đắt hơn.
- **storageacc2**: StorageV2 **Standard**, LRS → có Azure Files và **rẻ nhất**.

Đề không yêu cầu hiệu năng, chỉ yêu cầu giảm chi phí.""", ["storageacct", "files", "redundancy"],
  warn="Đáp án B của file gốc đúng, nhưng phần giải thích tiếng Anh viết sai rằng storageacc2 là Premium. Trong bảng, storageacc2 là StorageV2 Standard.")

X(360, """Cần chịu được **mất cả một region** và ít công quản trị → **Azure Files** với dự phòng **GRS/GZRS**: Azure tự sao chép dữ liệu sang region thứ hai, khi cần thì failover.

Lưu ý: GRS chỉ có trên share **standard (HDD)**, và share ở region phụ chỉ truy cập được **sau khi failover**. Cần profile sẵn ở hai region thì ghép với **FSLogix Cloud Cache**.""", ["redundancy", "fscloudcache", "storefs"])

X(361, """VM nào muốn vào Pool1 cũng phải đăng ký bằng **registration key** còn hạn, dù VM nằm ở region nào. Key có hạn tối đa 27 ngày, nên bước đầu là **tạo key mới cho Pool1**, rồi tạo VM ở West Europe và cài AVD Agent với key đó.

Session host không cần nói chuyện trực tiếp với nhau, nên không cần peering giữa hai region.""", ["addhost", "bcdrarch"])

X(362, """Đăng xuất khi **không hoạt động 30 phút** là giới hạn thời gian phiên của Remote Desktop Services trên session host. Vì chỉ có một host, dùng **Local Group Policy Editor trên Host1**: *Computer Configuration → Administrative Templates → Windows Components → Remote Desktop Services → Remote Desktop Session Host → Session Time Limits*.

- *Set time limit for active but idle Remote Desktop Services sessions* = 30 phút.
- *End session when time limits are reached* = Enabled, để phiên bị **đăng xuất** thay vì chỉ ngắt kết nối. Mục này cũng áp cho giới hạn phiên đang hoạt động nếu có đặt, còn ở đây chỉ đặt idle.""", ["security"])

X(363, """Azure chỉ nhận đĩa **VHD**, loại **fixed size**, kích thước là bội số của 1 MiB. ImageC.vhdx đang là **VHDX** và **dynamically expanding**, nên phải đổi cả hai:

`Convert-VHD -Path ImageC.vhdx -DestinationPath ImageC.vhd -VHDType Fixed`

Sau đó upload file VHD lên **Azure Blob Storage** (page blob) rồi tạo image từ đó. Gen 2 vẫn dùng được. Câu này gần giống Q317.""", ["vhdprep", "customimage"],
  warn="File gốc chỉ ghi phần chuyển đổi đĩa, không ghi nơi upload. Ô 2 (Azure Blob Storage) lấy theo Microsoft Learn và đáp án của Q317.")

X(364, """Chuyển hướng ổ đĩa từ máy người dùng vào phiên AVD là việc của **RDP Properties** trên host pool: `drivestoredirect:s:*` chuyển hướng **mọi ổ đĩa**, kể cả ổ cắm thêm sau khi đã kết nối. Đặt một lần, áp cho cả pool.

GPO trên session host dùng để **giới hạn** việc chuyển hướng, không phải để chọn các ổ được đưa vào phiên.""", ["rdp", "drives"])
