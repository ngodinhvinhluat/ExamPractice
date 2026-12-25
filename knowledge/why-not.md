# Vì sao các đáp án khác sai

Mỗi đáp án sai của từng câu có một dòng lý do, hiện dưới lời giải và trong ô so sánh khi chọn sai.
Định dạng (đọc bởi `tools/why_not.py`): `A` là đáp án trắc nghiệm, `[1]` là ô thứ nhất của câu Hotspot,
`[+]` là lựa chọn không dùng tới trong câu kéo thả hoặc câu bấm chọn. Câu Yes/No không nằm ở đây vì lời giải đã nói cả hai phía.

## Q1
- [1] A :: Bản ghi A chỉ trỏ tên tới một địa chỉ IPv4, không chứa được URL của feed.
- [1] CNAME :: CNAME chỉ trỏ tên này sang tên DNS khác, client không đọc được URL từ đó.
- [1] SRV :: SRV chỉ ra host và cổng của một dịch vụ. Email discovery của AVD không đọc loại bản ghi này.
- [2] https://rdweb.wvd.microsoft.com/api/feeddiscovery :: Thiếu `/arm/`, đây là feed của bản Classic. Resource tạo bằng ARM không hiện ở feed này.
- [2] https://rdweb.wvd.microsoft.com/Feed/webfeed.aspx :: Đây là địa chỉ feed kiểu cũ của bản Classic, không phải địa chỉ feed discovery của ARM.
- [2] webfeeddiscovery.aspx :: Chỉ là tên file, không phải URL đầy đủ nên client không biết kết nối tới đâu.

## Q2
- A :: Zone DNS của managed domain do Microsoft quản lý, không cần sửa trước.
- C :: Tên domain tùy chỉnh của tenant không liên quan tới việc join domain.
- D :: Cloud sync dùng cho AD on-premises, không cần cho Azure AD DS.

## Q3
- A :: Device2 chạy Windows 8.1, hệ điều hành này không còn được client hỗ trợ.
- C :: Cũng sai vì có Device2 (Windows 8.1).
- D :: Thiếu Device3. Windows 10 IoT Enterprise cũng nằm trong danh sách được hỗ trợ.

## Q4
- [1] Tablet only :: Thiếu điện thoại và laptop, trong khi app có bản cho Windows, macOS, iOS và Android.
- [1] Tablet and phone only :: Thiếu laptop. App có bản cho Windows và macOS.
- [1] Tablet and laptop only :: Thiếu điện thoại. App có bản cho iPhone và điện thoại Android.
- [2] Tablet only :: Thiếu laptop, là nơi web client chạy tốt nhất.
- [2] Tablet and phone only :: Web client không hỗ trợ trình duyệt trên điện thoại, và phương án này còn thiếu laptop.
- [2] Tablet, phone, and laptop :: Dư điện thoại. Chỉ app cài đặt mới dùng được trên điện thoại, web client thì không.

## Q5
- [1] Av2-series :: Av2 là dòng cơ bản, không có GPU và không hỗ trợ premium storage.
- [1] Dsv4-series :: Dsv4 có premium storage nhưng không có GPU, nên không hợp với render đồ họa nặng.
- [2] Av2-series :: Av2 rẻ nhưng không hỗ trợ premium storage, trong khi bảng yêu cầu bắt buộc có.
- [2] NVv3-series :: NVv3 chạy được, nhưng Office và Teams không cần GPU nên chi phí cao một cách lãng phí.

## Q6
- A :: Một pool không thể vừa single-session vừa multi-session, vừa có GPU vừa không có GPU.
- B :: Dù gộp cách nào thì Research (single-session) và Engineering (GPU) vẫn phải tách riêng khỏi nhau và khỏi IT.
- D :: Mỗi phòng ban một pool vẫn chạy được, nhưng tốn hơn. Finance chỉ dùng RemoteApp nên chung pool được với IT.

## Q7
- A :: Rule2 là VPN site-to-site tới Azure. Phiên AVD đi ra dịch vụ public của Microsoft, không đi qua VPN này.
- C :: Rule4 là lưu lượng Internet không thuộc Microsoft, nên tăng băng thông ở đây không giúp gì cho AVD.
- D :: Rule1 là VPN về văn phòng chính. Chi nhánh có đường Internet riêng nên phiên AVD không đi đường này.

## Q8
- A :: Resource provider Microsoft.DesktopVirtualization đã phải được đăng ký từ lúc tạo host pool.
- C :: Lệnh này chạy script bên trong VM. Nó có thể giúp cài agent, nhưng khi cài agent vẫn phải có registration key trước.
- D :: Role assignment cấp quyền cho người dùng, không giúp VM đăng ký vào host pool.

## Q9
- A :: Traffic Manager điều hướng DNS cho ứng dụng, không đo độ trễ từ người dùng tới từng region cho AVD.
- C :: Công cụ này theo dõi môi trường AVD đã chạy. Ở đây chưa triển khai nên chưa có dữ liệu.
- D :: Advisor đưa khuyến nghị tối ưu cho tài nguyên đang có, không gợi ý region theo độ trễ người dùng.

## Q10
- A :: Tạo gallery thứ hai và tự copy sẽ phải đồng bộ thủ công mỗi lần Image1 thay đổi.
- B :: Storage account/FSLogix không phải nơi lưu image để tạo session host.
- D :: Storage account/FSLogix không phải nơi lưu image để tạo session host.

## Q11
- [1] Microsoft 365 Enterprise E3 license :: Có quyền dùng Windows client trên AVD, nhưng không có quyền truy cập session host chạy Windows Server, lại đắt.
- [1] Windows 10 Enterprise E3 license :: Chỉ cấp quyền cho Windows Enterprise, không cấp quyền dùng RDS trên Windows Server.
- [1] Windows Server client access license (CAL) :: CAL thường chỉ cho phép dùng dịch vụ của server như file hay in ấn. Chạy desktop hoặc app từ xa cần thêm RDS CAL.
- [2] Microsoft 365 Enterprise E3 license :: Đủ quyền nhưng đắt hơn, vì kèm Office và các dịch vụ khác mà đề không cần.
- [2] Windows Server client access license (CAL) :: CAL dành cho Windows Server, không cấp quyền dùng Windows 10 Enterprise multi-session.
- [2] Windows Server Remote Desktop Services client access license (RDS CAL) :: RDS CAL chỉ dùng khi session host là Windows Server, không áp dụng cho Windows 10 multi-session.

## Q12
- A :: Data Lake Storage là kho dữ liệu phân tích, không phải SMB file share để FSLogix gắn VHDX.
- C :: Blob Premium nhanh nhưng không có SMB, nên profile container không dùng trực tiếp được.
- D :: Azure Files Standard chạy trên HDD, IOPS và độ trễ kém xa yêu cầu cao nhất của đề.

## Q13
- A :: 9,5 Mbps là 1,5 + 3 + 5, tức mới tính mỗi loại một người.
- C :: 110 Mbps tính cả 40 người, gồm cả người làm ở nhà không đi qua đường truyền văn phòng.
- D :: 220 Mbps gấp đôi cả trường hợp 40 người cùng ở văn phòng, không ứng với phép tính nào của đề.

## Q14
- B :: Azure DNS không phân giải được domain AD nội bộ.
- C :: Cấu hình DNS trên từng VM tốn công và dễ sai khi thêm VM mới.
- D :: Azure DNS không phân giải được domain AD nội bộ.

## Q15
- [1] The File Server Resource Manager role service :: File Server Resource Manager chỉ quản lý quota và lọc loại file, không tạo cluster.
- [1] The Remote Desktop Services role :: Role Remote Desktop Services dùng để cung cấp phiên từ xa, không liên quan tới lưu trữ S2D.
- [2] An additional Azure virtual machine that runs Windows Server 2019 :: Node thứ ba cũng giữ được quorum, nhưng tốn công cài đặt và vận hành thêm một VM.
- [2] An Azure NetApp Files share :: Azure NetApp Files là dịch vụ lưu trữ khác, thay thế S2D chứ không làm witness cho cluster.
- [2] Two shared disks :: S2D gộp đĩa cục bộ của từng node, không cần shared disk.

## Q16
- A :: Lock chỉ ngăn xóa hoặc sửa tài nguyên, không tăng quota.
- B :: Quota vCPU tính cả VM đã deallocate. Kể cả xóa hẳn một VM cũng chỉ thêm 8 vCPU, tổng trống 18, vẫn thiếu so với 32 vCPU cần dùng.
- D :: 4 host D4s_v3 cần 16 vCPU, vẫn nhiều hơn 10 vCPU còn trống.

## Q17
- A :: Đủ quyền nhưng đắt nhất trong các lựa chọn, trái yêu cầu giảm chi phí.
- B :: Office 365 E3 chỉ có ứng dụng Office và dịch vụ cloud, không kèm quyền dùng Windows Enterprise.
- C :: RDS CAL chỉ dùng khi session host chạy Windows Server, ở đây là Windows 10 multi-session.

## Q18
- [+] Generate a snapshot of VM1. :: Snapshot chỉ sao chép đĩa. Khi tạo version, bạn chọn thẳng VM1 đã generalize làm nguồn.
- [+] Back up VM1. :: Backup dùng để khôi phục VM1, không tạo ra image để triển khai VM mới.

## Q19
- A :: 1.0.0 vốn không phải bản mới nhất. Loại nó thì 1.2.0 vẫn được dùng mặc định.
- C :: Lock chỉ chống xóa hoặc sửa, không ảnh hưởng tới việc chọn version.
- D :: Tag chỉ là nhãn để phân loại. Azure không đọc tag khi chọn version mặc định.

## Q20
- [1] Access controls: Session :: Session chỉ điều khiển phiên sau khi đã cấp quyền, không có mục yêu cầu MFA.
- [1] Assignments: Conditions: Sign-in risk :: Sign-in risk là điều kiện để policy áp dụng khi lần đăng nhập có rủi ro. Đề yêu cầu MFA ở mọi lần kết nối.
- [1] Assignments: Conditions: User risk :: User risk là điều kiện khi tài khoản bị nghi lộ, không phải nơi bật MFA.
- [2] Access controls: Grant :: Grant quyết định có cho vào hay không, không đặt được chu kỳ xác thực lại 8 giờ.
- [2] Assignments: Conditions: Sign-in risk :: Sign-in risk chỉ lọc theo mức rủi ro của lần đăng nhập, không có thời gian xác thực lại.
- [2] Assignments: Conditions: User risk :: User risk chỉ lọc theo mức rủi ro của tài khoản, không có thời gian xác thực lại.

## Q21
- [1] Premium block blobs :: Block blobs chạy trên SSD nhưng chỉ chứa blob, không tạo được file share.
- [1] Premium page blobs :: Page blobs dành cho đĩa VHD, không tạo được file share.
- [1] Standard general-purpose v1 :: GPv1 lưu file share trên HDD, không đạt yêu cầu SSD.
- [1] Standard general-purpose v2 :: Loại standard của GPv2 cũng lưu file share trên HDD.
- [2] Premium block blobs :: Chỉ chứa blob, và chạy trên SSD trong khi Share2 cần HDD.
- [2] Premium file shares :: Premium chạy trên SSD và không có tier Transaction optimized hay Cool.
- [2] Premium page blobs :: Chỉ chứa page blob, và chạy trên SSD.
- [2] Standard general-purpose v1 :: GPv1 không có các tier Transaction optimized, Hot, Cool cho file share.

## Q22
- [+] Create a new NFS volume. :: FSLogix trên Windows gắn VHDX qua SMB. Volume NFS không dùng cho profile container của session host Windows.
- [+] Configure an Active Directory connection to the Azure AD tenant. :: Azure NetApp Files không kết nối thẳng tới tenant Azure AD. Active Directory connection cần AD DS hoặc Azure AD DS, và session host ở đây join domain on-premises.

## Q23
- [+] A-Series :: A-series là dòng cơ bản cho dev/test, không nổi trội về CPU, RAM hay GPU.
- [+] B-Series :: B-series dùng CPU credit, hợp với tải thấp và thất thường. Khi hết credit thì hiệu năng giảm.

## Q24
- [1] Azure Windows VM Sign-in :: App này dùng khi đăng nhập trực tiếp vào VM Azure bằng tài khoản Entra, không phải khi kết nối dịch vụ AVD.
- [1] litware.com :: litware.com là tên domain và tenant, không phải một cloud app để chọn.
- [2] Persistent browser session :: Tùy chọn này giữ đăng nhập sau khi đóng trình duyệt, ngược với ý bắt xác thực lại.
- [2] Use app enforced restrictions :: Tùy chọn này dành cho Exchange Online và SharePoint để giới hạn quyền trong app, không đặt được thời hạn 8 giờ.

## Q25
- [+] Automatic :: Automatic là kiểu gán desktop của personal host pool, không phải loại pool hay thuật toán cân bằng tải.
- [+] Depth-first :: Depth-first dồn đầy một host rồi mới sang host khác, nên phiên không được chia đều.
- [+] Direct :: Direct cũng là kiểu gán desktop của personal host pool, admin tự chỉ định từng người.
- [+] Personal :: Personal gán mỗi người một VM. 10 host không đủ cho 25 người và không tận dụng multi-session.

## Q27
- A :: Đúng dạng UNC nhưng sai endpoint. `blob.core.windows.net` là Blob Storage, không có SMB share.
- B :: Đúng endpoint `file` nhưng `https://` là địa chỉ REST. FSLogix cần đường dẫn UNC `\\...`.
- D :: Sai cả hai chỗ: endpoint blob và dạng `https://`.

## Q28
- [1] personal with direct assignment :: Personal chỉ có một người trên mỗi host, còn hình cho thấy có host tới 15 phiên.
- [1] personal with automatic assignment :: Cũng là personal nên cũng chỉ có một người trên mỗi host. Automatic chỉ là cách gán.
- [2] WVD-0, WVD-1, WVD-3, and WVD-6 :: Dư WVD-3, host này đã đủ 15 phiên.
- [2] WVD-0, WVD-1, WVD-2, WVD-5, and WVD-6 :: Dư WVD-2 và WVD-5, hai host này đang bật drain mode nên không nhận phiên mới.

## Q29
- [1] Enable-ScheduledTask :: Ngược lại: bật task sẽ khiến các gói ngôn ngữ bị dọn mất.
- [1] New-ScheduledTask :: Lệnh này tạo task mới, còn task cần xử lý đã có sẵn trong Windows.
- [1] Start-AppBackgroundTask :: Lệnh này chạy một background task của app, không tắt được task dọn dẹp.
- [2] "License Validation" :: Task này kiểm tra license của Windows, không đụng tới appx hay gói ngôn ngữ.
- [2] "RemoteFXvGPUDisableTask" :: Task này liên quan tới RemoteFX vGPU, không ảnh hưởng gói ngôn ngữ.

## Q30
- [+] Mark Temporary Storage (D:) as Active. :: Active đánh dấu phân vùng dùng để khởi động. Đĩa tạm không chứa hệ điều hành nên bước này sai và không giải phóng chữ D.
- [+] Move the page file to System Reserved. :: System Reserved chỉ có vài trăm MB, dành cho file khởi động, không đủ chỗ cho page file.

## Q31
- A :: Chỉ đổi tên máy trên image. Các VM tạo ra vẫn trùng SID và trùng tên với nhau.
- C :: Cũng chỉ đổi tên máy như A, không xóa SID.
- D :: Autopilot Reset đưa thiết bị do Intune quản lý về trạng thái sẵn sàng dùng, không generalize image.

## Q32
- B :: Gồm cả image specialized (Image2, Image4) và image không có ở West US (Image3, Image4).
- C :: Image2 đúng region nhưng là specialized, còn giữ tên và SID của máy gốc.
- D :: Dư Image2 vì là specialized.
- E :: Dư Image3. Image này đã generalize nhưng nằm ở West Europe, còn Pool1 ở West US.

## Q34
- [+] Create and assign a managed identity. :: Managed identity để tài nguyên Azure tự xác thực với dịch vụ khác. Volume SMB xác thực qua Active Directory.
- [+] Create an Azure file share. :: Azure file share thuộc storage account, là dịch vụ khác với Azure NetApp Files.

## Q38
- A :: Experience Estimator chỉ đo độ trễ mạng tới các region, không cho biết server hay client thiếu tài nguyên.
- B :: Lệnh này xem lượng dữ liệu của Log Analytics workspace, không liên quan tới phiên đang chậm.
- C :: Lệnh này chỉ liệt kê thông tin phiên như người dùng và trạng thái, không có số liệu khung hình bị bỏ.

## Q39
- [+] Create an Azure File Sync Storage Sync Service. :: Azure File Sync đồng bộ file server on-premises với Azure Files, không liên quan tới Azure NetApp Files.
- [+] Register for Azure NetApp Files. :: Đây là bước xin quyền dùng dịch vụ của thời kỳ đầu. Hiện chỉ cần đăng ký resource provider.

## Q40
- B :: Role Cloud device administrator chỉ quản lý thiết bị trong Entra ID.
- C :: License M365 không liên quan đến domain join.
- D :: Là bước cần thêm nếu Admin1 là tài khoản cloud-only có từ trước. Nhưng chỉ đổi mật khẩu thì Admin1 chưa có quyền join máy vào managed domain.

## Q41
- B :: Workspace chỉ gom các application group để hiện cho người dùng.
- C :: Host pool là đối tượng quản lý của AVD. Đĩa phải gắn vào từng VM, không gắn ở cấp pool.
- D :: Default Desktop là application group dùng để cấp desktop cho người dùng, không chứa đĩa.

## Q42
- [1] 15 sessions :: 15 phiên là kiểu đặt cho pooled, template này là Personal.
- [1] 99,999 sessions :: Đây là bẫy từ giá trị `maxSessionLimit` trong template. Personal host pool bỏ qua giá trị này.
- [2] a RemoteApp named Desktop :: Template tạo personal desktop, người dùng nhận cả desktop chứ không phải một RemoteApp.
- [2] a permanently assigned virtual machine :: VM chỉ gắn cố định sau lần kết nối đầu tiên. Gán sẵn từ trước là kiểu Direct, còn template dùng Automatic.

## Q43
- A :: A-series là dòng cơ bản cho dev/test, không có cơ chế CPU credit.
- B :: D-series có hiệu năng CPU ổn định, không tích lũy credit để vượt baseline.
- C :: H-series dành cho tính toán hiệu năng cao, đắt và không có credit.

## Q44
- A :: Image Windows 10 multi-session + Microsoft 365 Apps trên Marketplace đã cài sẵn FSLogix, nên không cần cài lại.
- B :: Tắt shared key không cần thiết.
- D :: FSLogix dùng xác thực Kerberos qua AD (Azure AD DS), không dùng SAS.

## Q45
- [+] storage2 :: storage2 là Premium BlockBlobStorage: đắt hơn mức cần cho image và không có SMB share cho profile.
- [+] storage3 :: storage3 là Premium page blobs: chỉ hợp với đĩa VHD, không có SMB share và đắt hơn storage1.

## Q46
- B :: Đúng định dạng VHD nhưng là dynamically expanding. Azure cần fixed size.
- C :: Là fixed size nhưng định dạng VHDX, phải chuyển sang VHD trước.
- D :: Sai cả hai: định dạng VHDX và loại dynamically expanding.

## Q47
- A :: SourceVM3 đang ở Audit mode, chưa chạy generalize nên còn thông tin riêng của máy.
- B :: SourceVM1 là specialized, còn nguyên SID, tên máy và dữ liệu người dùng.
- C :: Gồm cả SourceVM1 và SourceVM3 chưa generalize.
- D :: Dư SourceVM1 vì là specialized.

## Q48
- A :: Cũng dùng SSD nhưng đắt hơn và cấu hình nhiều bước hơn, trái yêu cầu giảm chi phí và công quản trị.
- B :: Rẻ hơn nhưng chạy trên HDD, không đạt yêu cầu SSD.
- C :: Chạy trên SSD nhưng không có SMB share, FSLogix không gắn trực tiếp được.

## Q50
- A :: Scaling plan chỉ bật tắt host theo giờ, không đổi hệ điều hành.
- B :: Workspace chỉ là nơi hiển thị application group, không tạo ra desktop Windows 11.
- C :: Các host trong một pool phải giống nhau. Trộn Windows 11 vào pool Windows 10 thì người dùng có thể rơi vào host Windows 10.

## Q52
- A :: Subnet1 đang chứa 10 session host, nên không thu nhỏ dải của nó khi các VM vẫn dùng IP trong đó được.
- B :: Đây là bước tiếp theo. Hiện Subnet1 đã chiếm hết 10.10.0.0/16 nên không còn dải trống để tạo GatewaySubnet.
- D :: NSG chỉ lọc lưu lượng, không tạo ra chỗ trống cho gateway.

## Q53
- A :: Workspace2 ở West US, khác location với host pool ở East US.
- C :: Thiếu Workspace3. Workspace này ở resource group khác nhưng cùng East US nên vẫn dùng được.
- D :: Dư Workspace2 và Workspace4 vì cả hai ở West US.

## Q54
- [1] 2 :: 2 host chỉ là 10% của 20 host, còn cấu hình là 20%.
- [1] 16 :: 16 host là 80%, tức phần còn lại chưa được bật.
- [1] 20 :: 20 host là toàn bộ pool. Ramp-up chỉ bật tối thiểu 20%, các host khác bật dần khi vượt capacity threshold.
- [2] to the session host that has the lowest CPU usage :: Bộ cân bằng tải của AVD dựa trên số phiên, không dựa trên mức CPU.
- [2] to the session host with the most connections that has not reached the limit :: Đây là mô tả của Depth-first, còn exhibit đặt Breadth-first.

## Q55
- [1] 75 :: 75 host là lấy 1.200 / 16, tức tính cả ba ca cùng lúc. Các ca không chồng nhau.
- [1] 400 :: 400 là số người mỗi ca, không phải số host.
- [1] 1200 :: 1.200 là tổng số người dùng, không phải số host.
- [2] 2 :: 2 vCPU chỉ đủ khoảng 8 người mức Medium, mà mỗi host phải chạy 16 người.
- [2] 8 :: 8 vCPU dư gấp đôi nhu cầu, tốn chi phí hơn mức cần.
- [2] 16 :: 16 vCPU dư gấp bốn lần nhu cầu.

## Q56
- A :: Một node thì không thành cluster chịu lỗi được.
- B :: 2 node cần có witness. Không có witness thì hỏng một node là mất quorum.
- D :: 4 node chạy được nhưng không phải số tối thiểu.

## Q57
- [+] Activity log :: Activity log chỉ ghi lại các thao tác quản lý đã xảy ra, không có gì để cấu hình.
- [+] Access control (IAM) :: IAM dùng để gán role, không chứa ba thiết lập này.
- [+] Tags :: Tags chỉ gắn nhãn để phân loại tài nguyên.
- [+] Diagnose and solve problems :: Mục này dùng để chẩn đoán lỗi.
- [+] Scaling plan :: Scaling plan bật tắt host theo lịch và tải, khác với Start VM on connect.
- [+] Scheduled agent updates :: Mục này chỉ đặt giờ cập nhật AVD agent.
- [+] Locks :: Locks ngăn xóa hoặc sửa tài nguyên.
- [+] Application groups :: Đây là nơi quản lý desktop và RemoteApp cấp cho người dùng.
- [+] MSIX packages :: Đây là nơi thêm gói MSIX cho app attach.
- [+] Session hosts :: Mục này quản lý từng host, ví dụ drain mode, không có registration key hay scale factor.

## Q58
- [1] Desktop Virtualization Contributor :: Quản lý được toàn bộ tài nguyên AVD, rộng hơn mức cần.
- [1] Desktop Virtualization Host Pool Contributor :: Chỉ quản lý host pool, không tạo được application group.
- [1] Desktop Virtualization Workspace Contributor :: Chỉ quản lý workspace, không tạo được application group.
- [2] 1 :: Một app group chỉ thuộc một host pool, nên 1 không phủ hết hai pool pooled.
- [2] 3 :: 3 là tính cả Pool3. Pool3 là personal, theo quy tắc của đề thì không dùng RemoteApp.
- [2] 22 :: 22 là tổng số session host. App group tạo theo host pool, không theo từng host.

## Q59
- B :: Image2 là specialized, còn giữ tên và SID của máy gốc.
- C :: Dư Image2 vì là specialized.
- D :: Dư Image3 vì image này ở West Europe, còn Pool1 ở West US.
- E :: Gồm cả image specialized và image sai region.

## Q60
- A :: Connections giữ thông tin ghép nối như shared key. Dải mạng on-premises khai báo ở local network gateway.
- B :: Subnets chia dải IP bên trong VNet1, không chỉ đường tới mạng on-premises.
- D :: Sửa DNS chỉ giúp phân giải tên. Ở đây thiếu route tới 192.168.11.0/24.
- E :: RDP Properties chỉ điều khiển trải nghiệm phiên như redirect thiết bị, độ phân giải.

## Q61
- B :: Sửa thuộc tính hiển thị của desktop đã publish, như tên thân thiện.
- C :: Sửa thiết lập host pool, như load balancing và max session limit.
- D :: Sửa thuộc tính của workspace.
- E :: Sửa trạng thái đăng ký của host trong pool, như cho phép phiên mới. Không đổi được license của VM.

## Q62
- [1] Bicep file :: Đề hỏi định dạng mà portal nhận trực tiếp, đó là ARM template dạng JSON. Bicep phải biên dịch sang ARM trước.
- [1] MSI package :: MSI là bộ cài ứng dụng, không phải file cấu hình triển khai.
- [1] Windows executable :: File EXE cũng là chương trình cài đặt, portal không nhận làm custom configuration.
- [2] Azure SQL Database :: Đây là cơ sở dữ liệu, không lưu file template để tải qua URL.
- [2] Netlogon share on a domain controller :: Netlogon là share nội bộ của domain, dịch vụ Azure không đọc được qua URL.
- [2] Sysvol share on a domain controller :: Sysvol cũng là share nội bộ của domain, dùng cho GPO và script.

## Q63
- [1] Geo-redundant storage (GRS) :: GRS sao chép sang region khác, nhưng premium file shares không hỗ trợ.
- [1] Locally-redundant storage (LRS) :: LRS chỉ giữ dữ liệu trong một datacenter, kém bền hơn ZRS.
- [2] Block blobs :: Block blobs không có SMB share cho FSLogix.
- [2] Page blobs :: Page blobs dành cho đĩa VHD, cũng không có SMB share.

## Q64
- A :: Role này chỉ dành cho Blob Storage, không có tác dụng với Azure Files.
- B :: Chỉ xem và đọc, không tạo hay ghi được file VHDX.
- D :: Chỉ đọc, trong khi profile phải được ghi mỗi phiên.
- E :: Đủ quyền nhưng thêm quyền sửa NTFS ACL, vượt quá mức cần.

## Q65
- B :: GPO này chỉ bật các tính năng bảo mật có sẵn của Windows, không cài Microsoft Antimalware for Azure.
- C :: RDP Properties chỉ điều khiển trải nghiệm phiên, không cài phần mềm.
- D :: Không có Windows feature nào cài sản phẩm này, và làm từng máy cũng tốn công.

## Q66
- [+] Assignments: Users and groups :: Mục này chọn ai chịu policy. Đề hỏi hai thiết lập chỉ ra tài nguyên và yêu cầu MFA.
- [+] Assignments: Conditions :: Conditions thu hẹp phạm vi theo vị trí hay thiết bị, trong khi đề yêu cầu MFA cho mọi kết nối.
- [+] Access controls: Session :: Session đặt tần suất đăng nhập và giới hạn trong app, không có tùy chọn bắt MFA.

## Q71
- A :: Conditional Access quyết định ai được đăng nhập và với điều kiện nào, không kiểm soát chương trình chạy trong phiên.
- B :: IAM cấp quyền quản lý tài nguyên Azure, không chặn được file .exe.
- C :: RDP Properties điều khiển redirect thiết bị và hiển thị, không giới hạn ứng dụng.

## Q73
- A :: Role definition là khuôn mẫu quyền. Đã có sẵn Desktop Virtualization User nên không cần tạo mới.
- B :: Nhóm này cho phép RDP trực tiếp vào VM, không làm desktop xuất hiện trong AVD.
- C :: Cấp quyền admin trên VM là quá rộng, và cũng không làm desktop xuất hiện trong AVD.

## Q74
- A :: Cho phép sửa toàn bộ host pool, rộng hơn mức cần khi đã có registration token.
- C :: Nhóm này quản trị managed domain. Quyền này lớn hơn mức cần cho việc thêm session host.
- D :: License Microsoft 365 cho người dùng quyền sử dụng dịch vụ, không cấp quyền quản trị host pool.

## Q76
- A :: Role của Azure chỉ cấp quyền trên host pool, không đưa ai vào nhóm local Administrators.
- B :: Role trên VM cấp quyền quản lý VM trong Azure. Cách này còn phải gán thủ công từng máy.
- D :: Thiết lập này chỉ áp dụng cho máy Azure AD joined, còn các VM ở đây join domain on-premises.

## Q77
- [1] Security Admin at the root management group level :: Đây là role của Azure, áp dụng cho subscription và tài nguyên bên dưới, không quản lý thông tin bảo mật ở cấp tenant.
- [1] Security Admin at the subscription level :: Chỉ thấy trong từng subscription, đúng là tình trạng hạn chế User1 đang gặp.
- [2] External Identity Provider administrator :: Role này chỉ quản lý nhà cung cấp danh tính bên ngoài, không gán được role.
- [2] Global administrator :: Gán được, nhưng là role cao nhất của tenant. Đề yêu cầu quyền tối thiểu.

## Q78
- [+] Create a computer account for storage1. :: storage1 đã xác thực bằng fabrikam.com, nên tài khoản máy của nó trong domain đã có.
- [+] Generate a shared access signature (SAS). :: SAS dùng cho truy cập qua REST. FSLogix truy cập SMB bằng danh tính người dùng.
- [+] Create a shared folder object for Profiles1. :: Shared folder object chỉ giúp người dùng tìm share trong AD, không cấp quyền truy cập.

## Q79
- A :: Managed1 là danh tính gắn cho Host1 dùng. VM đang tắt không thể tự gọi lệnh bật chính nó.
- C :: Azure Automation chỉ cần khi dùng runbook tự viết, không phải bên thực hiện Start VM on connect.
- D :: Danh tính của Host1 cũng không dùng được khi VM đang tắt.
- E :: Dịch vụ Compute quản lý VM, còn lệnh bật là do dịch vụ AVD gửi khi có người kết nối.

## Q80
- A :: Bastion là một đường kết nối quản trị khác, không phải điều kiện để bật JIT.
- C :: IAM của host pool cấp quyền trên đối tượng AVD, không tạo NSG cho VM.
- D :: JIT cũng làm việc được với NSG ở subnet, nên lựa chọn này gần đúng. Đáp án của đề chọn NSG gắn vào từng NIC vì áp dụng riêng cho năm session host.

## Q81
- [1] AG1 :: Application group chỉ gom app và người dùng, không có managed identity.
- [1] Pool1 :: App1 chạy trong VM, nên danh tính phải bật trên từng VM chứ không ở host pool.
- [1] WS1 :: Workspace chỉ hiển thị app group cho người dùng.
- [2] AG1 :: App group không có RDP Properties riêng.
- [2] Host1 and Host2 :: Đề hỏi chỗ cấu hình cho App1 trong AVD, đó là RDP Properties của host pool, đặt một lần cho cả hai host.
- [2] WS1 :: Workspace không có thiết lập redirect thiết bị.

## Q82
- [+] On Bastion1, enable Kerberos authentication. :: Kerberos là một tùy chọn xác thực, không phải điều kiện để dùng native client.
- [+] On Host1, enable just-in-time (JIT) VM access. :: JIT chỉ mở cổng quản trị tạm thời. Bastion kết nối được tới IP private mà không cần JIT.

## Q83
- [1] the Cloud Cache folder only :: Script có thêm các file VHD, VHDX trên share của storageacct1 và storageacct2.
- [1] storageacct1 and storageacct2 only :: Danh sách `$filelist` đã có hai storage account, nhưng `$Cloudcache = $true` nên khối `If` cuối script thêm cả thư mục Cache và Proxy của Cloud Cache.
- [2] Cache folder only :: Script còn loại trừ Media-stack và các file `*.txt`.
- [2] Media-stack folder and Cache folder :: Thiếu dòng `%appdata%\Microsoft\Teams\*.txt`.

## Q84
- [+] Azure Windows VM Sign-in :: App này dành cho đăng nhập trực tiếp vào VM Azure bằng tài khoản Entra, không phải SSO của AVD.
- [+] Office 365 :: Office 365 gồm Exchange, SharePoint, Teams, không liên quan tới kết nối AVD.
- [+] Windows Virtual Desktop Client :: Đây là app của phần mềm client. Policy cần nhắm vào tài nguyên được truy cập là Azure Virtual Desktop.

## Q85
- [+] Networking :: Networking quản lý NIC và rule NSG, không có nút gửi yêu cầu JIT.
- [+] Disks :: Disks quản lý đĩa của VM.
- [+] Size :: Size đổi cỡ VM.
- [+] Advisor recommendations :: Mục này chỉ hiện khuyến nghị tối ưu.
- [+] Extensions + applications :: Mục này cài extension và ứng dụng lên VM.
- [+] Continuous delivery :: Mục này thiết lập CI/CD cho VM.
- [+] Availability + scaling :: Mục này xem và đặt tùy chọn sẵn sàng, mở rộng.
- [+] Identity :: Identity bật managed identity cho VM.
- [+] Properties :: Properties chỉ hiện thông tin của VM.
- [+] Locks :: Locks ngăn xóa hoặc sửa VM.

## Q86
- B :: Tắt clipboard chỉ chặn copy và paste, người dùng vẫn chụp được màn hình.
- C :: Microsoft không có VM extension riêng cho tính năng này.
- D :: Thiết lập này chỉ ảnh hưởng cách truyền video, không chống chụp màn hình.

## Q87
- [1] Compress Policy1.xml. :: Nén file không đổi được định dạng. Windows chỉ đọc policy dạng nhị phân.
- [1] Digitally sign Policy1.xml. :: Ký số là tùy chọn để chống sửa policy, không bắt buộc và không thay cho bước chuyển sang nhị phân.
- [2] C:\Windows\System32\AppLocker :: Đây là thư mục của AppLocker, một công nghệ khác.
- [2] C:\Windows\System32\Configuration :: Đây là thư mục cấu hình của PowerShell DSC.
- [2] C:\Windows\SystemResources\Windows\UI.AccountsControl :: Đây là thư mục tài nguyên giao diện của Windows, không chứa policy.

## Q88
- A :: FSLogix không nhận UPN làm tên khóa trong `ObjectSpecific`.
- B :: Dạng DOMAIN\user cũng không được nhận làm tên khóa trong `ObjectSpecific`.
- C :: Chỉ có tên ngắn thì càng không xác định được đúng tài khoản.

## Q89
- A :: Gói này gồm bảo mật danh tính và quản lý thiết bị, không có Defender for Servers.
- B :: Gói này có Defender for Endpoint cho thiết bị người dùng, không gồm JIT cho VM Azure, và đắt.
- C :: Plan 1 rẻ hơn nhưng không có JIT.

## Q95
- [1] Azure Windows VM Sign-in :: App này dành cho đăng nhập trực tiếp vào VM Azure, không phải kết nối dịch vụ AVD.
- [1] litware.com :: litware.com là tên domain và tenant, không phải tài nguyên để chọn.
- [2] Persistent browser session :: Giữ đăng nhập sau khi đóng trình duyệt, ngược với yêu cầu xác thực lại.
- [2] Use app enforced restrictions :: Chỉ dùng với Exchange Online và SharePoint, không đặt được thời hạn 8 giờ.

## Q96
- B :: Cần tắt Security defaults trước khi bật policy, nhưng riêng việc tắt không tạo ra yêu cầu xác thực lại. Đáp án của đề chọn bước tạo policy.
- C :: Mục này chọn phương thức được dùng, như Authenticator hay FIDO2, không đặt được chu kỳ 6 giờ.
- D :: MFA thêm một bước xác minh khi đăng nhập, không quy định bao lâu phải đăng nhập lại.

## Q98
- A :: Chạy onboarding trước sysprep khiến mọi VM tạo từ image trùng danh tính thiết bị trong Defender.
- C :: MSIX dùng để đóng gói ứng dụng, không onboard thiết bị.
- D :: Automation task chạy các việc quản lý tài nguyên theo lịch, không gắn việc onboard vào image.

## Q99
- [1] User3 only :: Host1 có watermarking nhưng User1, User2, User4 đều dùng client có hỗ trợ nên vẫn kết nối được.
- [1] User1 and User3 only :: Thiếu User2 và User4. Remote Desktop client cho Windows và cho iOS đều hỗ trợ watermarking.
- [1] User1, User2, and User3 only :: Thiếu User4. Client iOS có hỗ trợ watermarking.
- [1] User1, User2, and User4 only :: Thiếu User3. Host1 có public IP nên User3 dùng mstsc kết nối trực tiếp, không qua AVD.
- [2] User3 only :: User3 dùng mstsc, không hỗ trợ watermarking khi đi qua AVD. Host2 không có public IP để kết nối trực tiếp.
- [2] User1 and User3 only :: Dư User3 (mstsc), và thiếu User2, User4.
- [2] User1, User2, and User3 only :: Dư User3 (mstsc), và thiếu User4 dùng client iOS.
- [2] User1, User2, User3 and User4 :: Dư User3. mstsc không vào được Host2.

## Q100
- [1] A FIDO2 security key :: FIDO2 xác thực bằng khóa vật lý và PIN hoặc vân tay, không có bước nhập số khớp.
- [1] Certificate-based authentication :: Xác thực bằng chứng chỉ, không có bước nhập số khớp.
- [1] Temporary Access Pass :: Đây là mã tạm để đăng nhập lần đầu hoặc khôi phục, không phải number matching.
- [1] Third-party software OATH tokens :: OATH token sinh mã 6 số để người dùng gõ vào. Number matching thì ngược lại, app yêu cầu nhập số đang hiện trên màn hình đăng nhập.
- [2] Each session host :: Phương thức xác thực là thiết lập của tenant, không đặt trên từng session host.
- [2] Pool1 :: Host pool không có mục cấu hình phương thức xác thực.

## Q101
- [1] Authentication context :: Authentication context dùng để gắn yêu cầu cho một phần dữ liệu hay hành động trong app, không chọn được app AVD.
- [1] User actions :: User actions chỉ có các việc như đăng ký thông tin bảo mật hoặc đăng ký thiết bị.
- [2] Sign-in risk level :: Sign-in risk lọc theo mức rủi ro, không phân biệt được trình duyệt với app.
- [2] User risk level :: User risk lọc theo rủi ro của tài khoản, cũng không phân biệt được trình duyệt.
- [3] Require approved client app :: Yêu cầu dùng app được duyệt trên thiết bị di động, trong khi người dùng ở đây dùng trình duyệt.
- [3] Require authentication strength :: Cách này chỉ định chính xác phương thức nên cũng làm được trên thực tế. Đáp án của đề chọn Require multifactor authentication.

## Q102
- [1] A compliance policy in Intune :: Compliance policy chỉ đánh giá thiết bị đạt chuẩn hay chưa, không đặt cấu hình clipboard.
- [1] A web content filtering policy in Defender for Endpoint :: Web content filtering chặn website theo nhóm nội dung, không liên quan clipboard.
- [1] RDP properties :: RDP properties tắt clipboard cả hai chiều. Đề chỉ cần chặn chiều từ session host ra máy cục bộ.
- [2] A compliance policy in Intune :: Compliance policy không chặn được website.
- [2] A configuration profile in Intune :: Đề cần dựa trên dữ liệu Defender Threat Intelligence, nên chọn policy của Defender for Endpoint.
- [2] RDP properties :: RDP properties không kiểm soát truy cập web trong phiên.

## Q103
- B :: User2 là cloud-only, không có tài khoản trong AD DS nên không đăng nhập được host join contoso.com.
- C :: User3 là guest từ fabrikam.com, cũng không có tài khoản trong AD DS.
- D :: Gồm cả User2 và User3, hai tài khoản không có trong AD DS.

## Q104
- A :: Session behavior chỉ có các mục như kết nối lại và tự dò băng thông.
- B :: Đúng về kỹ thuật nhưng phải làm thủ công trên 10 máy, trái yêu cầu giảm công quản trị.
- D :: Display chỉ chỉnh độ phân giải và số màn hình.

## Q105
- A :: Azure Firewall lọc lưu lượng mạng, không cho mở phiên quản trị từ portal.
- C :: Conditional Access đặt điều kiện đăng nhập, không tạo đường kết nối tới VM.
- D :: Defender for Cloud theo dõi và cảnh báo bảo mật, không mở phiên RDP.

## Q106
- B :: 3 giờ nằm ở User Configuration của AADDC Computers. Computer Configuration được ưu tiên hơn.
- C :: 6 giờ nằm ở User Configuration của AADDC Users, thua giới hạn đặt ở Computer Configuration.
- D :: 8 giờ nằm ở Computer Configuration của AADDC Users. GPO này gắn vào OU người dùng nên phần máy không áp dụng cho session host.

## Q108
- B :: RDP Shortpath tạo đường UDP nhanh hơn, không giới hạn vị trí người dùng.
- C :: Session host nối ra gateway của Microsoft theo reverse connect, nên NSG không thấy IP của người dùng.
- D :: Azure Firewall trong VNet cũng không thấy kết nối từ người dùng tới gateway của Microsoft.

## Q109
- A :: User1 đã nằm trong Include list rồi. Exclude list luôn thắng nên thêm nữa cũng không có tác dụng.
- B :: Gỡ cả Group2 sẽ bật profile container lại cho mọi thành viên của nhóm, không chỉ User1.
- D :: Group3 còn có User2, nên cách này đổi luôn cả User2.

## Q110
- [1] Device platforms under Conditions :: Device platforms chỉ lọc theo hệ điều hành thiết bị, không đặt ra yêu cầu.
- [1] Session :: Session áp dụng sau khi đã vào, như tần suất đăng nhập.
- [1] Target resources :: Target resources chọn app được bảo vệ, không đặt yêu cầu MFA.
- [2] Device platforms under Conditions :: Mục này chỉ chọn nền tảng như Windows hay iOS, không kiểm tra thiết bị compliant.
- [2] Session :: Session không có tùy chọn kiểm tra thiết bị compliant.
- [2] Target resources :: Target resources chỉ chọn app được bảo vệ.

## Q111
- [1] User1 only :: User1 là cloud-only, không có tài khoản AD DS để đăng nhập host của Pool1.
- [1] User1 and User2 only :: Dư User1 vì là cloud-only.
- [1] User1 and User3 only :: User1 (cloud-only) và User3 (guest) đều không có tài khoản AD DS, và còn thiếu User2.
- [1] User1, User2, and User3 :: Dư User1 và User3, hai tài khoản không có trong AD DS.
- [2] User1 only :: Thiếu User2 và User3. Host Entra joined nhận cả tài khoản hybrid và guest.
- [2] User2 only :: Thiếu User1 và User3. Host Entra joined không đòi hỏi tài khoản AD DS.
- [2] User1 and User2 only :: Thiếu User3. Đây là đáp án theo tài liệu cũ, trước khi hỗ trợ external identity.
- [2] User1 and User3 only :: Thiếu User2. Tài khoản hybrid cũng có danh tính Entra nên đăng nhập được.

## Q113
- A :: User1 chưa đồng bộ lên Entra ID nên không lấy được Kerberos ticket từ Entra.
- C :: Dư User1 vì chưa đồng bộ.
- D :: Dư User3. User3 là cloud-only, theo tài liệu dùng cho đề thì Entra Kerberos chỉ hỗ trợ tài khoản hybrid.
- E :: Dư User1 (chưa đồng bộ) và User3 (cloud-only).

## Q114
- B :: Đĩa gắn vào từng host không dùng chung được, và đề yêu cầu lưu profile trong Azure với quyền trên share.
- C :: Tùy chọn này chỉ đổi cách portal đọc dữ liệu, không cấp quyền SMB cho tài khoản Entra.
- E :: Block blobs không có file share nên không gán được quyền share.

## Q115
- [+] Overview :: Overview chỉ hiện tổng quan.
- [+] Insights and reporting :: Mục này là báo cáo tác động của các policy.
- [+] Diagnose and solve problems :: Mục này dùng để chẩn đoán lỗi.
- [+] Manage: Named locations :: Named locations khai báo vị trí mạng, không quy định phương thức xác thực.
- [+] Manage: Custom controls (Preview) :: Custom controls chuyển người dùng sang dịch vụ xác thực bên ngoài.
- [+] Manage: Terms of use :: Terms of use bắt người dùng chấp nhận điều khoản.
- [+] Manage: VPN connectivity :: Mục này cấp chứng chỉ cho kết nối VPN.
- [+] Manage: Authentication contexts :: Authentication contexts gắn nhãn cho dữ liệu hoặc hành động cần bảo vệ thêm.
- [+] Manage: Classic policies :: Classic policies là policy kiểu cũ đã ngừng dùng.
- [+] Monitoring: Sign-in logs :: Sign-in logs chỉ ghi lại các lần đăng nhập.
- [+] Monitoring: Audit logs :: Audit logs chỉ ghi lại thay đổi cấu hình.

## Q116
- C :: App attach dùng để cấp ứng dụng, không onboard thiết bị vào Defender.
- D :: Onboard trước khi generalize khiến mọi VM tạo từ image trùng danh tính thiết bị.

## Q117
- [1] Authentication context :: Authentication context bảo vệ thêm một phần dữ liệu trong app, không chọn được dịch vụ AVD.
- [1] User actions :: User actions chỉ có việc đăng ký thông tin bảo mật hoặc đăng ký thiết bị.
- [2] Sign-in risk :: Case phân biệt theo trình duyệt và client, không theo mức rủi ro đăng nhập.
- [2] User risk :: Case cũng không nhắc tới rủi ro của tài khoản.
- [3] Grant: Require approved client app :: Yêu cầu app được duyệt áp dụng cho thiết bị di động, không ép dùng Authenticator.
- [3] Session: Require token protections for sign-in sessions (Preview) :: Bảo vệ token chống bị đánh cắp phiên, không chọn phương thức xác thực.
- [3] Session: Use Global Secure Access security profile :: Global Secure Access quản lý lưu lượng mạng, không chọn phương thức xác thực.

## Q119
- [1] Account protection :: Account protection là nơi cài Windows Hello và khóa động.
- [1] App & browser control :: Mục này chứa SmartScreen và chống khai thác lỗ hổng, không có Controlled folder access.
- [1] Device security :: Device security chứa Secure Boot, TPM và core isolation.
- [1] Firewall & network protection :: Mục này chỉ quản lý tường lửa.
- [2] Account protection :: Account protection chỉ liên quan tới đăng nhập tài khoản.
- [2] Device security :: Device security chỉ liên quan tới bảo vệ phần cứng.
- [2] Firewall & network protection :: Mục này chỉ quản lý tường lửa.
- [2] Virus & threat protection :: Mục này quét virus và chống ransomware. Reputation-based protection nằm ở App & browser control.

## Q120
- [+] Delete the share1 snapshots. :: Không cần xóa snapshot. Chỉ cần dừng backup rồi gỡ đăng ký storage account khỏi Vault1.
- [+] Disable soft delete for share1. :: Soft delete bảo vệ dữ liệu khi xóa nhầm, không ngăn việc chuyển vault.

## Q121
- A :: Lệnh này tạo app registration trong Entra ID, không liên quan RemoteApp.
- B :: Lệnh này đổi thuộc tính của cả application group, không đổi tên từng app.
- C :: Lệnh này gắn application group vào workspace.

## Q122
- A :: AppLocker chỉ quyết định chương trình nào được chạy, không chặn copy và paste.
- B :: Lock chỉ ngăn xóa hoặc sửa tài nguyên Azure.
- C :: Role Reader cho người dùng xem cấu hình host pool, không ảnh hưởng tới clipboard.

## Q124
- B :: Mục này chọn nơi phát âm thanh của phiên, không bật được tính năng gọi của Teams.
- C :: Add-in này chỉ thêm nút tạo cuộc họp trong Outlook.
- D :: Cho phép dùng micro trong phiên, nhưng Teams vẫn thiếu thành phần WebRTC để tối ưu cuộc gọi.

## Q125
- A :: Profile container chứa dữ liệu người dùng, FSLogix không đọc rule masking ở đó.
- B :: Rule phải nằm trên máy chạy ứng dụng. Máy Windows 10 của người dùng chỉ là client.

## Q126
- B :: Không phải lệnh của Remote Desktop client.
- C :: mstsc mở Remote Desktop Connection cũ, không quản lý workspace của AVD.
- D :: Không phải lệnh của Remote Desktop client.

## Q127
- B :: FSLogix chỉ lưu và gắn profile, không đổi cách GPO áp dụng.
- C :: Mandatory profile là profile chỉ đọc dùng chung, không làm Policy1 có hiệu lực.
- D :: Restricted groups quản lý thành viên của nhóm local.

## Q128
- B :: Tính năng có sẵn này dành cho RDS truyền thống, không kết nối được AVD.
- C :: Phần mềm này phải cài đặt, mà người dùng không có quyền cài.
- D :: mstsc kết nối trực tiếp tới một máy, không đọc được feed của AVD.

## Q129
- A :: Role ở host pool là quyền quản trị pool, không cấp desktop cho người dùng.
- B :: Nhóm này cho phép RDP trực tiếp, không quyết định ai thấy tài nguyên trong AVD.
- C :: Role trên session host cấp quyền với VM, không publish desktop cho người dùng.

## Q130
- A :: Đây là role của RDS truyền thống để phân phối phiên. AVD đã có broker do Microsoft quản lý.
- B :: Application Gateway cân bằng tải web, không mở phiên RDP từ portal.
- D :: Đây là role cho phép Windows Server chạy phiên của người dùng, không tạo đường quản trị từ portal.

## Q131
- C :: RemoteApp group đã có sẵn, chỉ cần thay app bên trong.
- D :: App1 là MSI cài trực tiếp trên host, không phải gói MSIX.
- E :: Quyền gắn với application group và không đổi, nên không cần gán lại.
- F :: Không có gói MSIX nào để xóa.

## Q132
- A :: EXE phải cài vào hệ điều hành của session host.
- B :: MSI cũng phải cài vào hệ điều hành của session host.
- C :: APPX là định dạng cũ. Theo đề, app attach dùng gói MSIX.

## Q133
- [1] Configure network routing. :: Network routing chỉ chọn đường Internet hay đường Microsoft cho endpoint public, không đưa storage vào VNet.
- [1] Configure the storage account type. :: Loại tài khoản ảnh hưởng tốc độ lưu trữ, không rút ngắn đường mạng tới session host.
- [2] Enable Write Accelerator. :: Write Accelerator tăng tốc ghi đĩa trên VM dòng M, không liên quan mạng.
- [2] Add additional network adapters. :: Băng thông giới hạn theo cỡ VM. Thêm NIC không làm tăng tổng băng thông.

## Q134
- A :: Registration token dùng để thêm session host vào pool, ba host này đã ở trong pool.
- B :: Session host đang dùng FSLogix profile nên agent đã được cài.
- C :: File `.fxr` và `.fxa` dùng được ngay, không có bước biên dịch.

## Q135
- B :: Workspace chỉ có tên hiển thị và danh sách app group.
- C :: RDP Properties không có giới hạn thời gian phiên.
- D :: JIT chỉ mở cổng quản trị trong một khoảng thời gian, không áp dụng cho phiên AVD.

## Q136
- [+] Upload the MSIX package to Share1. :: Session host mount image VHDX hoặc CIM, không mount trực tiếp gói `.msix`.
- [+] Generate an encryption certificate. :: MSIX cần chứng chỉ để ký gói. Chứng chỉ mã hóa không thay được.

## Q137
- [1] Configure a shared access signature (SAS). :: SAS dành cho truy cập REST, không cấp quyền SMB theo người dùng.
- [1] Enable encryption by using customer-managed keys. :: Khóa mã hóa do khách hàng quản lý chỉ bảo vệ dữ liệu lưu trữ, không giúp xác thực.
- [1] Configure Azure Active Directory Domain Services (AD DS) integration. :: Môi trường này dùng domain contoso.com on-premises, không có managed domain Azure AD DS.
- [2] Storage Blob Data Contributor :: Role này chỉ dành cho Blob, không áp dụng cho file share.
- [2] Storage Blob Data Reader :: Cũng chỉ dành cho Blob, và chỉ đọc.
- [2] Storage File Data SMB Share Reader :: Chỉ đọc, trong khi profile cần được ghi.

## Q141
- A :: Module này quản lý Automation account và runbook.
- B :: Module này quản lý VM. Nó tắt được VM nhưng không đăng xuất từng phiên AVD.
- C :: Module này quản lý lịch bảo trì của tài nguyên Azure.

## Q142
- B :: Kết nối của người dùng đi tới gateway của Microsoft, không qua Azure Firewall trong VNet.
- C :: NSG cũng không thấy IP của người dùng vì session host dùng reverse connect.
- D :: Route chỉ đổi đường đi của lưu lượng trong VNet, không chặn theo vị trí người dùng.

## Q143
- A :: Dịch vụ này phải cài trên VM. Trên máy người dùng, Remote Desktop client đã có sẵn phần nhận media.
- B :: Key này báo cho Teams biết nó đang chạy trong AVD, nên phải đặt trên VM.
- D :: Teams chạy trong phiên từ xa, nên bản cần cài nằm trên VM.

## Q144
- A :: VHDLocations dành cho profile container thường. Để cùng CCDLocations thì FSLogix không dùng Cloud Cache.
- C :: Cloud Cache là một tính năng của FSLogix, gỡ agent thì không dùng được nữa.
- D :: Office Container chỉ tách riêng dữ liệu Office, không bật Cloud Cache.

## Q145
- B :: Application Masking ẩn ứng dụng, font hoặc file theo người dùng, không tắt profile container.
- C :: AppLocker chỉ chặn hoặc cho phép chạy ứng dụng.
- D :: RDP Properties chỉ điều khiển trải nghiệm phiên.

## Q148
- A :: User2 dùng Internet Explorer, trình duyệt này không được web client hỗ trợ.
- C :: Gồm cả User2 (Internet Explorer) và User3 (trình duyệt trên iOS).
- D :: Cả hai người này đều dùng trình duyệt không được hỗ trợ.
- E :: Dư User2 vì dùng Internet Explorer.

## Q149
- B :: ALLUSERS=2 để Windows Installer tự chọn. Đi kèm MSIINSTALLPERUSER=1 thì thành cài riêng cho một người.
- C :: Tham số này yêu cầu cài riêng cho từng người dùng, ngược với đề.

## Q150
- B :: Account2 là storage account GPv2, chạy file share trên HDD nên hiệu năng thấp nhất.
- C :: Azure Files cũng xác thực được bằng AD DS, nhưng hiệu năng tối đa thấp hơn Azure NetApp Files.

## Q151
- A :: Đổi loại pool và cân bằng tải chỉ thay đổi cách chia phiên, không đưa máy vào Intune.
- B :: Tương tự A, breadth-first cũng chỉ là cách chia phiên.
- C :: Windows 10 Enterprise thường đã quản lý được bằng Intune. Vấn đề là máy chưa có danh tính Entra để enroll.

## Q152
- [1] 5 :: 5 là số VM, chưa nhân với số phiên mỗi host.
- [1] 10 :: 10 là giới hạn của một host, chưa nhân với 5 host.
- [1] 15 :: 15 là cộng 5 + 10. Phép đúng là nhân.
- [1] 30 :: 30 chỉ ứng với 3 host. Số 3 trong exhibit là availability zone, không phải số host.
- [1] 150 :: 150 là nhân thêm số 3 của availability zone, không liên quan tới số phiên.
- [2] On five different session hosts :: Đây là kết quả của breadth-first, còn exhibit đặt depth-first.
- [2] On three different session hosts :: Số 3 là availability zone. Depth-first dồn phiên vào một host trước.

## Q153
- B :: CCDLocations dùng cho Cloud Cache, cần nhiều vị trí lưu và cấu hình phức tạp hơn.
- C :: ProfileDirSDDL đặt quyền cho thư mục profile, không đặt đường dẫn.
- D :: Chỉ đổi thứ tự tên thư mục giữa username và SID.

## Q154
- C :: Application Masking ẩn ứng dụng theo người dùng, không triển khai OneDrive.
- D :: Bản per-user cài vào profile từng người, mỗi người phải cài riêng và không hợp với host dùng chung.
- E :: OneDrive có bộ cài per-machine riêng cho máy dùng chung, không cần đóng gói app attach.

## Q155
- A :: Rdpshell.exe là shell của phiên RemoteApp, không lắng nghe kết nối.
- C :: Raserver.exe thuộc Remote Assistance.
- D :: Mstsc.exe là ứng dụng phía client, không nhận kết nối đến.

## Q156
- [1] Exclude.xml :: FSLogix chỉ tìm đúng tên `redirections.xml`, không đọc `Exclude.xml`.
- [1] Redirect.xml :: Thiếu phần đuôi của tên. File phải là `redirections.xml`.
- [2] KeepLocalDir :: KeepLocalDir quyết định có giữ thư mục `local_%username%` sau khi đăng xuất hay không.
- [2] NoProfileContainingFolder :: Bỏ việc tạo thư mục con theo SID khi lưu container, không liên quan file cấu hình.

## Q157
- [+] Configure the EndOfLifeDate property for the image. :: Thuộc tính này đánh dấu ngày hết hạn của image, không giúp tạo version mới.
- [+] Capture VM1 as a managed image. :: Đề cần image version trong gallery. Managed image là loại tài nguyên riêng, tạo ra thì phải thêm một bước nữa.

## Q159
- [1] User2 only :: Thiếu ba người. Theo đáp án của đề, cả bốn client đều kết nối được desktop.
- [1] User1 and User2 only :: Thiếu User3 và User4. Client Windows 10 và Android đều hỗ trợ screen capture protection cho desktop.
- [1] User2 and User3 only :: Thiếu User1 và User4, tức web client và client Android.
- [1] User1, User2, and User3 only :: Thiếu User4. Bản Android mới có hỗ trợ.
- [2] User2 only :: Thiếu ba người so với đáp án của đề.
- [2] User1 and User2 only :: Thiếu User3 và User4 so với đáp án của đề.
- [2] User2 and User3 only :: Thiếu User1 và User4 so với đáp án của đề.
- [2] User1, User2, and User3 only :: Thiếu User4. Bản Android mới có hỗ trợ RemoteApp.

## Q160
- [+] Configure an Azure Storage connection string. :: Connection string dùng cho ứng dụng gọi API, không dùng cho SMB.
- [+] Create a blob container. :: FSLogix profile container cần file share, không phải blob container.
- [+] Create a Premium page blobs storage account. :: Page blobs chạy trên SSD nhưng không có SMB share.

## Q161
- [1] PreventLoginWithFailure :: Khóa này chặn đăng nhập khi gắn profile lỗi. FSLogix vẫn chưa hoạt động nếu thiếu `Enabled`.
- [1] FlipFlopProfileDirectoryName :: Khóa này chỉ đổi thứ tự tên thư mục giữa username và SID.
- [1] DeleteLocalProfileWhenVHDShouldApply :: Khóa này xóa profile cục bộ cũ khi đã có container, không bật FSLogix.
- [2] ODFC :: ODFC là tên nhánh registry của Office Container, không phải tên giá trị.
- [2] Profiles :: Profiles là tên khóa cha, không phải giá trị chứa đường dẫn.
- [2] VHDLocations :: VHDLocations nhận đường dẫn UNC thường, không nhận chuỗi `type=smb,connectionString=`.

## Q162
- [+] Configure a Microsoft-managed encryption key. :: Dữ liệu được mã hóa sẵn bằng khóa do Microsoft quản lý, không cần cấu hình.
- [+] Create a file share. :: Trong Azure NetApp Files, bạn tạo volume. File share là khái niệm của Azure Files.

## Q163
- A :: Đúng tính năng nhưng Pool1 có 100 người dùng, ảnh hưởng lớn hơn khi bản cập nhật bị lỗi.
- C :: Scaling plan bật tắt host theo tải, không nhận bản cập nhật sớm.
- D :: Pool2 đúng là nơi nên thử, nhưng scaling plan không giúp thử bản cập nhật.

## Q164
- [+] Assign a role-based access control (RBAC) role. :: RBAC share-level cũng là lớp quyền cần có. Trong câu này, thao tác ứng với share1 là cấp quyền NTFS trên thư mục.
- [+] Select Azure AD Kerberos. :: Azure AD Kerberos dành cho host Azure AD joined hoặc hybrid. Ở đây host join Domain1 nên dùng AD DS.
- [+] Generate a shared access signature (SAS) token. :: SAS dành cho truy cập REST, không dùng cho SMB theo người dùng.

## Q165
- [1] FSLogixAppsSetup.exe only :: Thiếu các công cụ Rule Editor để tạo rule.
- [1] FSLogixAppsRuleEditorSetup.exe only :: Thiếu agent FSLogix, Rule Editor cần agent để thử rule.
- [1] FSLogixAppsSetup.exe and FSLogixAppsRuleEditorSetup.exe only :: Thiếu bộ soạn rule Java để quản lý phiên bản Java.
- [1] FSLogixAppsSetup.exe and FSLogixAppsJavaRuleEditorSetup.exe only :: Thiếu Rule Editor chính để tạo rule ẩn ứng dụng.
- [2] FSLogixAppsRuleEditorSetup.exe only :: Rule Editor chỉ để tạo rule. Không có agent thì host không áp dụng được rule.
- [2] FSLogixAppsSetup.exe and FSLogixAppsRuleEditorSetup.exe only :: Dư Rule Editor, trái yêu cầu cài ít thành phần nhất.
- [2] FSLogixAppsSetup.exe and FSLogixAppsJavaRuleEditorSetup.exe only :: Dư bộ soạn rule Java.
- [2] FSLogixAppsSetup.exe, FSLogixAppsRuleEditorSetup.exe, and FSLogixAppsJavaRuleEditorSetup.exe :: Dư cả hai bộ soạn rule.

## Q166
- A :: Thiếu Pool2, pool này cũng chạy Windows Enterprise multi-session.
- B :: Pool4 chạy Windows Server 2022, vẫn cần RDS CAL.
- D :: Dư Pool4 (Windows Server) và thiếu Pool2.
- E :: Cả hai pool này đều chạy Windows Server nên cần RDS CAL.

## Q167
- A :: Profile container lưu dữ liệu người dùng, không phải nguồn để publish ứng dụng.
- B :: File path trỏ tới ứng dụng đã cài sẵn trên host, nên ứng dụng có mặt cả khi không có phiên.
- C :: Start menu cũng chỉ liệt kê ứng dụng đã cài sẵn trên host.

## Q168
- B :: User settings đặt quyền mặc định của người dùng trong tenant, không có thời hạn xác thực.
- C :: Validation environment chỉ để nhận bản cập nhật dịch vụ sớm.
- D :: JIT chỉ mở cổng quản trị tạm thời cho VM.

## Q169
- A :: Application Gateway chỉ xử lý HTTP và HTTPS. WAF là lớp bảo vệ ứng dụng web.
- B :: Front Door phân phối ứng dụng web toàn cầu, không chuyển tiếp RDP.
- D :: Cũng là Application Gateway, chỉ khác là không có WAF.

## Q170
- [1] Azure block blobs :: Block blobs không có SMB share.
- [1] Azure NetApp Files :: Volume SMB của Azure NetApp Files cần AD DS hoặc Entra Domain Services, môi trường này không có.
- [1] Azure page blobs :: Page blobs cũng không có SMB share.
- [2] HKLM\Software\FSLogix\Profiles\CCDLocations :: CCDLocations dùng cho Cloud Cache, đề không yêu cầu nhiều vị trí lưu.
- [2] HKLM\Software\Policies\FSLogix\ODFC\VHDLocations :: Nhánh ODFC dành cho Office Container, không phải profile container.

## Q171
- B :: Pool1 đã có App1, thêm host pool chỉ tăng chi phí.
- C :: Đề yêu cầu tính theo per-user access pricing, mua thêm license F3 vừa sai yêu cầu vừa tốn.
- D :: Tách subscription làm tăng chi phí hạ tầng. Per-user access pricing dùng được ngay trên Sub1.

## Q172
- B :: Dư Pool3. Windows 10 Pro không được hỗ trợ app attach.
- C :: Dư Pool4 (Windows Server) và thiếu Pool1.
- D :: Dư Pool3 vì chạy Windows 10 Pro.
- E :: Dư Pool3 (Windows 10 Pro) và Pool4 (Windows Server).

## Q173
- B :: App này dùng để đăng nhập trực tiếp vào VM Azure bằng tài khoản Entra, không phải SSO của AVD.
- C :: Đây là app của dịch vụ Windows 365 Cloud PC.
- D :: App này dùng khi lấy feed và kết nối dịch vụ, không giữ thiết lập RDP này.

## Q174
- A :: User1 là cloud-only nên không có SID của AD để rule áp dụng.
- C :: Dư User1 vì là cloud-only.
- D :: User1 (cloud-only) và User3 (guest) đều không có SID của AD.
- E :: Dư User1 và User3.

## Q175
- [+] Store the MSIX package in Azure Files. :: Session host mount file VHDX, không mount trực tiếp gói MSIX.
- [+] Use the Convert-VHD PowerShell cmdlet to convert App1 into a VHDX file. :: Convert-VHD chỉ chuyển giữa VHD và VHDX, không biến file MSI thành image.

## Q176
- A :: FSLogix không đọc file tên này.
- C :: FSLogix không có file cấu hình `.config`, thiết lập của nó nằm trong registry.
- D :: File loại trừ dùng định dạng XML, không phải JSON.

## Q177
- A :: OneDrive chỉ đồng bộ file, không mang theo toàn bộ profile như thiết lập ứng dụng và registry.
- B :: Chỉ đồng bộ một số thiết lập Windows, không mang dữ liệu và không hỗ trợ Windows Server.
- D :: User profile disks gắn với RDS truyền thống, không hỗ trợ tốt OneDrive.

## Q178
- A :: Chỉ bỏ thư mục con theo SID khi lưu container.
- C :: Chỉ chọn chế độ truy cập đọc/ghi hoặc chỉ đọc khi có nhiều phiên.
- D :: Xóa profile cục bộ đã có khi container áp dụng, nhưng không chặn đăng nhập khi storage không truy cập được.

## Q179
- A :: Thiếu share1. Azure Files cũng là SMB share.
- C :: cont1 và cont2 là blob container, session host không mount image từ đó được.
- D :: Dư cont1 (blob container) và thiếu share2.
- E :: Dư cont1 và cont2.

## Q180
- B :: .NET Framework 4.8 không nằm trong điều kiện cài Teams mới trên AVD.
- D :: XNA là thư viện làm game cũ, không liên quan.
- E :: Windows App cài trên thiết bị người dùng để kết nối, không cài trên session host.

## Q181
- [+] AppGroup1 :: Application group không có private endpoint.
- [+] Host1 :: Session host là VM trong VNet, không phải sub-resource của Private Link cho AVD.

## Q183
- [+] Create an inbound rule for destination port 3389. :: Cổng 3389 dành cho RDP trực tiếp. AVD không cần mở cổng vào, và cổng này không liên quan media của Teams.
- [+] Set the IsWVDEnvironment registry key to a DWORD value of 1. :: Khóa này đặt trên session host để Teams nhận biết môi trường AVD. Chỉ có khóa mà thiếu WebRTC Redirector thì media vẫn không chuyển về client.

## Q184
- B :: Khóa này trên Device1 chỉ chạy OneDrive của máy cục bộ, không chạy trong phiên RemoteApp.
- D :: Advanced chỉ nhận các thuộc tính RDP, không khởi chạy chương trình.
- E :: Device1 chỉ là máy client. Chính sách này dành cho session host.
- F :: Chính sách này cải thiện hiển thị của RemoteApp, không tự chạy OneDrive.

## Q185
- A :: Connection information chứa các tùy chọn xác thực và đường kết nối, không có độ phân giải.
- B :: Scaling plan chỉ bật tắt host theo lịch và tải.
- C :: Session behaviour chứa các mục như kết nối lại và tự dò băng thông, không có độ phân giải.

## Q186
- [1] Client devices only :: OneDrive phải chạy trong phiên từ xa, nên cài ở máy client không có tác dụng.
- [1] Client devices and session hosts :: Phần cài trên client là thừa, trái yêu cầu giảm công quản trị.
- [2] Client devices only :: Registry của máy client không ảnh hưởng tới phiên từ xa.
- [2] Client devices and session hosts :: Phần cấu hình trên client là thừa.

## Q187
- A :: Session host join Entra Domain Services, không join domain on-premises, nên nguồn danh tính này không khớp.
- B :: share1 đã có sẵn và case yêu cầu lưu mọi profile ở đó.
- C :: Blob Storage không có SMB share cho FSLogix.

## Q188
- [1] C:\Windows :: Windows không tìm template trong thư mục này.
- [1] C:\Windows\en-US :: Đây là thư mục ngôn ngữ của Windows, không phải nơi chứa template.
- [1] C:\Windows\System32 :: System32 chứa file hệ thống, Group Policy Editor không đọc template ở đây.
- [1] C:\Windows\System32\en-US :: Cũng không phải nơi chứa template.
- [1] C:\Windows\PolicyDefinitions\en-US :: Thư mục con `en-US` dành cho file ngôn ngữ `.adml`, không phải `.admx`.
- [2] C:\Windows :: Windows không tìm template trong thư mục này.
- [2] C:\Windows\en-US :: Thiếu cấp `PolicyDefinitions`.
- [2] C:\Windows\System32 :: Group Policy Editor không đọc template ở đây.
- [2] C:\Windows\System32\en-US :: Thiếu cấp `PolicyDefinitions`.
- [2] C:\Windows\PolicyDefinitions :: Đây là chỗ của file `.admx`. File `.adml` phải nằm trong thư mục con theo ngôn ngữ.

## Q189
- A :: Không gán người dùng trực tiếp vào host pool được, nên Pool1 và Pool2 đều sai.
- B :: Dư Pool2 vì là host pool, và thiếu AppGrp1.
- D :: Dư Host1. Host này thuộc pool pooled, broker tự chọn host nên không gán cố định cho ai.

## Q190
- A :: Depth-first dồn đầy từng host, trái yêu cầu phân phối phiên trên mọi host đang chạy.
- C :: Azure Load Balancer không bật thêm VM và không phân phối phiên AVD.
- D :: Sai cả hai: load balancer không bật thêm host, và depth-first không chia đều phiên.

## Q191
- [1] as soon as the updates are released :: Chỉ pool bật Validation environment mới nhận bản cập nhật sớm. Pool1 đang đặt No.
- [1] once the updates are generally available :: Cũng hợp lý với pool có Validation environment = No. Đáp án của đề chọn chu kỳ 30 ngày.
- [2] evenly distributed across all available hosts :: Chia đều là breadth-first, còn exhibit đặt depth-first.
- [2] rejected once five sessions are established :: 5 là giới hạn của mỗi host, không phải của cả pool. Host đầu đầy thì phiên mới sang host tiếp theo.

## Q192
- B :: gMSA dùng cho dịch vụ chạy trong domain, không xác thực được với Azure Resource Manager.
- C :: Connection asset phải tự quản lý thông tin đăng nhập, tốn công hơn managed identity.
- D :: Run As account dùng chứng chỉ phải gia hạn, và Microsoft đã ngừng hỗ trợ.

## Q193
- A :: Lệnh này hiện thông tin phần cứng và hệ điều hành.
- C :: Lệnh này chỉ hiện tên tài khoản đang đăng nhập.
- D :: Lệnh này liệt kê tài khoản cục bộ, không phải phiên đang chạy.

## Q194
- B :: Thiếu share1. Recovery Services vault cũng backup được Azure file share.
- C :: Dư Image1, Image2 vì image không phải đối tượng Azure Backup hỗ trợ, và thiếu share1.
- D :: Dư Image1. Image trong Compute Gallery không backup được.
- E :: Dư cả hai image.

## Q195
- [+] Create an Azure NetApp account. :: Volume chứa profile đã có, nên NetApp account cũng đã có.
- [+] Register the NetApp Resource Provider. :: Provider đã được đăng ký khi tạo volume.

## Q196
- A :: Lệnh này thuộc AVD Classic đã ngừng, không dùng với AVD bản ARM.
- C :: Lệnh này gửi yêu cầu HTTP chung, không phải cmdlet dành cho việc đăng xuất.
- D :: Lệnh này xóa alias trong PowerShell, không liên quan phiên người dùng.

## Q197
- A :: Diagnostic settings chỉ gửi log của host pool đi nơi khác.
- B :: Task này thực hiện việc tắt bật, còn danh sách loại trừ đọc từ biến.
- D :: Action group gửi thông báo khi có alert.

## Q198
- B :: Snapshot chỉ là bản sao đĩa tại một thời điểm, không có quy trình failover.
- C :: GRS sao chép dữ liệu storage, không sao chép VM đang chạy.
- D :: Đây là chiến lược active-passive tự dựng, không phải bước đầu để failover các VM hiện có.

## Q202
- A :: Agent AVD đã có sẵn trên session host và không gửi số liệu CPU cho giải pháp này.
- B :: Change tracking ghi lại thay đổi phần mềm và file, không đo CPU.
- C :: Power Management chỉ đặt chế độ ngủ của Windows.

## Q203
- A :: Gallery có sẵn image ở hai region nhưng chưa có host nào ở West US để kết nối.
- B :: Không đặt session host của nhiều region trong một host pool cho mục đích này, vì broker có thể đưa người dùng sang region xa ngay cả khi bình thường.
- D :: Site Recovery phải khởi động VM khi failover nên chậm hơn host pool đã chuẩn bị sẵn.
- E :: Khôi phục từ backup chậm nhất trong các lựa chọn.

## Q204
- A :: Event hub chuyển log ra hệ thống ngoài như SIEM, Insights không đọc từ đó.
- C :: Storage account chỉ lưu log lâu dài, không truy vấn được bằng Insights.

## Q205
- A :: Validation environment không đánh giá cấu hình bảo mật.
- B :: Nó cũng không đo dung lượng của session host.
- C :: Thử failover là việc của Site Recovery.

## Q206
- A :: Cài đặt này chọn định dạng và ngôn ngữ hiển thị, không ngăn Windows gỡ gói.
- B :: Múi giờ không liên quan tới gói ngôn ngữ.
- C :: Chỉ ẩn trang cài đặt với người dùng, task dọn dẹp vẫn chạy.

## Q207
- [1] *.wvd.microsoft.us :: Đây là endpoint dịch vụ AVD của Azure Government.
- [1] *eh.servicebus.windows.net :: Endpoint này dùng cho chẩn đoán và giám sát.
- [1] gcs.prod.monitoring.core.windows.net :: Endpoint này dùng cho agent gửi dữ liệu giám sát.
- [2] 80 :: Cổng 80 dùng cho HTTP, như kiểm tra chứng chỉ.
- [2] 389 :: Cổng 389 là LDAP, dùng với domain controller.
- [2] 443 :: Cổng 443 dùng cho kết nối tới dịch vụ AVD, không phải KMS.

## Q208
- A :: Loại image không quyết định việc quản lý bằng Intune. Vấn đề là máy chưa có danh tính Entra.
- C :: Đổi loại pool không đưa máy vào Intune.
- D :: Cân bằng tải chỉ quyết định phiên vào host nào.

## Q209
- A :: Thiếu share1. Recovery Services vault backup được Azure file share.
- C :: Dư Image1, Image2 và thiếu share1.
- D :: Dư Image1. Image trong gallery không backup được.
- E :: Dư Image1 và Image2.

## Q211
- [1] Azure Backup :: Backup chỉ giúp khôi phục sau sự cố, không giữ kết nối khi một datacenter hỏng.
- [1] Azure Site Recovery :: Site Recovery phải trả thêm phí sao chép và cần failover.
- [1] Azure Traffic Manager :: Traffic Manager điều hướng DNS cho ứng dụng web, không điều hướng phiên AVD.
- [2] Geo-redundant storage (GRS) :: GRS chống lỗi cả region nhưng đắt hơn, và bản sao trong region chính vẫn nằm ở một datacenter.
- [2] Geo-zone-redundant storage (GZRS) :: GZRS đủ bền nhưng đắt hơn mức đề cần.
- [2] Locally-redundant storage (LRS) :: LRS chỉ lưu trong một datacenter, hỏng datacenter là mất truy cập.

## Q212
- A :: Volume mới là chỗ lưu trống, không chứa bản cũ của file.
- B :: Backup vault không bảo vệ Azure NetApp Files.
- D :: Recovery Services vault cũng không phải cách người dùng tự lấy lại file trên volume này.

## Q214
- A :: Service endpoint nối VNet tới dịch vụ PaaS như Storage, không nối tới một VM ở VNet khác.
- C :: Route table chỉ đổi đường đi, chưa có kết nối giữa hai VNet thì không tới được.
- D :: Traffic Manager chỉ trả lời DNS, lưu lượng không đi qua nó.

## Q215
- A :: Đăng ký lại host không tạo ra bản dự phòng ở West US.
- B :: Cách này được, nhưng phải tự dựng và duy trì thêm hai pool nên tốn công và chi phí hơn.
- C :: Lệnh này đăng xuất người dùng ở bản Classic, không phải giải pháp khôi phục.

## Q216
- C :: Service Health báo sự cố của nền tảng Azure, không quản lý bản vá.
- D :: Application Insights theo dõi hiệu năng ứng dụng.
- E :: Network Watcher chẩn đoán mạng.

## Q217
- B :: Conditional Access đặt điều kiện đăng nhập, không chặn copy file trong phiên.
- C :: Compliance policy chỉ đánh giá thiết bị.
- D :: Làm được, nhưng phải tạo và gán profile rồi chờ máy đồng bộ. Sửa RDP properties một chỗ nhanh hơn.

## Q218
- [+] Configure a managed identity. :: Backup vault có sẵn system-assigned managed identity. Việc cần làm là cấp quyền cho nó.
- [+] Create a Recovery Services vault. :: Recovery Services vault backup cả VM, không backup riêng managed disk.

## Q219
- A :: Thiếu Device3. Windows 10 IoT Enterprise cũng được hỗ trợ.
- B :: Dư Device2 (Windows 8.1) và thiếu Device3.
- D :: Dư Device2 vì chạy Windows 8.1.

## Q220
- A :: Mã hóa đĩa bảo vệ dữ liệu lưu trữ, không bật Secure Boot hay vTPM.
- C :: Managed identity cho VM truy cập tài nguyên Azure.
- D :: Thiết lập này chỉ chọn cách gắn NSG.

## Q221
- [1] personal host pool that uses automatic assignment. :: Personal chỉ có một người mỗi host, còn exhibit có host chứa 59 phiên.
- [1] personal host pool that uses direct assignment. :: Cũng là personal, nên không thể có 59 phiên trên một host.
- [1] pooled host pool that uses breadth-first load balancing. :: Breadth-first chia đều phiên, còn exhibit cho thấy phiên dồn vào một host.
- [2] 15 :: Mất một host thì ba host còn lại chỉ nhận 45 phiên, thiếu so với 60.
- [2] 30 :: Đủ chỗ, nhưng depth-first sẽ dồn tới 30 phiên vào một host nên hiệu năng kém hơn.
- [2] 60 :: Một host phải gánh cả 60 phiên, hiệu năng kém nhất.

## Q222
- [1] Backup1 only :: Backup vault không phải nơi backup Azure file share theo đề.
- [1] Backup1 and Backup2 only :: Sai loại vault, và Backup2 còn khác region.
- [1] Backup1 and Recovery1 only :: Dư Backup1 vì sai loại vault.
- [1] Recovery1 and Recovery2 only :: Dư Recovery2. Vault này ở Central US, còn share ở West US.
- [1] Backup1, Backup2, Recovery1 and Recovery2 :: Chỉ Recovery1 vừa đúng loại vừa đúng region.
- [2] Recovery1 only :: Recovery Services vault backup cả VM, không backup riêng data disk.
- [2] Backup1 and Backup2 only :: Dư Backup2 vì ở Central US.
- [2] Backup1 and Recovery1 only :: Dư Recovery1 vì không backup riêng data disk.
- [2] Recovery1 and Recovery2 only :: Sai loại vault, và Recovery2 còn khác region.
- [2] Backup1, Backup2, Recovery1 and Recovery2 :: Chỉ Backup1 vừa đúng loại vừa đúng region.

## Q223
- A :: Load balancer rule chia lưu lượng mạng, không bật tắt session host.
- C :: VM scale set tự co giãn VM nhưng không biết số phiên AVD.
- D :: Availability set chỉ phân tán VM để giảm rủi ro phần cứng.

## Q224
- A :: Profile container không phải nơi lưu image, và GRS không giúp phân phối image cho việc tạo VM.
- C :: Gallery thứ hai phải tự sao chép lại mỗi khi Image1 thay đổi.
- D :: File trong share không dùng để tạo session host, và phải tự đồng bộ.

## Q225
- A :: Template chỉ áp dụng lúc triển khai, không ngăn ai đó thêm extension về sau.
- C :: Công cụ này quản lý từng máy Windows, không kiểm soát extension của Azure.
- D :: Group Policy cấu hình bên trong Windows. Các máy này cũng không join AD DS nên không nhận GPO từ domain.

## Q226
- A :: Automation task chỉ có sẵn một số việc quản lý đơn giản, không phải giải pháp mà đề chọn để bật tắt cả nhóm VM.
- B :: IAM dùng để gán quyền, không đặt giờ chạy cho VM.
- C :: Service Health chỉ báo sự cố và bảo trì của Azure.

## Q227
- A :: ZRS chỉ sao chép giữa các zone trong một region, hỏng cả region thì không dùng được.
- B :: Site Recovery bảo vệ VM, không bảo vệ file share chứa profile.
- D :: Khôi phục từ backup phải làm thủ công và mất thời gian.
- E :: Chỉ ghi vào một nơi. Region đó hỏng thì không gắn được profile.

## Q228
- [+] storage3 :: storage3 dùng page blobs, không có file share.
- [+] storage4 :: storage4 dùng block blobs, không có file share.

## Q230
- [1] Drain mode :: Drain mode chặn phiên mới vào host, không bật thêm host.
- [1] RDP Properties :: RDP Properties chỉ điều khiển trải nghiệm phiên.
- [1] Start VM on Connect :: Chỉ bật VM khi có người kết nối mà không còn chỗ, không điều chỉnh theo lịch và ngưỡng tải như scaling plan.
- [2] Desktop Virtualization Contributor for RG1 :: Sai role. Role này quản lý đối tượng AVD, không có quyền bật VM.
- [2] Desktop Virtualization Contributor for Sub1 :: Đúng phạm vi nhưng sai role, vì không có quyền bật VM.
- [2] Desktop Virtualization Power on Contributor for RG1 :: Đúng role nhưng phạm vi hẹp hơn mức Microsoft hướng dẫn cho autoscale là subscription.

## Q231
- [1] Virtual Machine Administrator Login :: Role này cho người dùng đăng nhập vào VM với quyền admin.
- [1] Virtual Machine User Login :: Role này cho người dùng đăng nhập vào VM với quyền thường.
- [2] Pool1 :: Pool1 không chứa quyền trên VM. VM là tài nguyên riêng trong resource group.
- [2] RG1 :: Phạm vi này cũng chứa đủ các VM nên có thể chạy được. Đáp án của đề chọn subscription theo hướng dẫn của portal.

## Q232
- A :: Cân bằng tải chỉ chọn host cho phiên, không đổi giao thức truyền.
- C :: Scaling plan bật tắt host theo tải.
- D :: Tag chỉ là nhãn để phân loại tài nguyên.

## Q233
- B :: Nhóm này đo tài nguyên mỗi phiên như CPU và bộ nhớ, không đo chất lượng khung hình.
- C :: Nhóm này đo mức dùng GPU, không cho biết khung hình bị giảm chất lượng.
- D :: Nhóm này chỉ đếm số phiên đang có.

## Q234
- [1] 1 :: Đặt được 1, nhưng tối đa là 2.
- [1] 3 :: Vượt giới hạn 2.
- [1] 4 :: Vượt giới hạn 2.
- [1] 7 :: Vượt giới hạn 2. Bạn chọn ngày trong tuần cho từng cửa sổ, không phải mỗi ngày một cửa sổ.
- [2] 1 :: Ít hơn giới hạn thực tế là 4.
- [2] 2 :: Ít hơn giới hạn thực tế là 4.
- [2] 3 :: Ít hơn giới hạn thực tế là 4.
- [2] 7 :: Nhiều hơn giới hạn thực tế là 4.

## Q235
- [1] From Backup1, create a backup policy only. :: Backup vault không backup Azure VM.
- [1] From Recovery1, create a standard backup policy only. :: Standard policy không hỗ trợ VM Trusted launch.
- [1] From Recovery1, create a standard backup policy or an Enhanced backup policy :: Dư Standard policy, vì Pool1 dùng Trusted launch.
- [2] From Backup1, create a backup policy only. :: Backup vault không backup Azure VM.
- [2] From Recovery1, create a standard backup policy only. :: Thiếu Enhanced policy, VM Standard cũng dùng được policy này.
- [2] From Recovery1, create an Enhanced backup policy only. :: Thiếu Standard policy, VM Standard dùng được cả hai.

## Q237
- A :: SP1 đúng region nhưng dành cho personal host pool.
- C :: Dư SP1 vì là loại personal.
- D :: SP1 và SP4 đều là loại personal, SP4 còn sai region.
- E :: Dư SP3. Đúng loại pooled nhưng ở West US.
- F :: Chỉ SP2 đúng cả region lẫn loại pool.

## Q238
- A :: Giới hạn băng thông tính chung cho cả VM, thêm NIC không tăng tổng.
- B :: Giảm độ trễ và tải CPU, nhưng vẫn không vượt được giới hạn của cỡ VM.
- D :: Cải thiện đường truyền của phiên RDP, không tăng băng thông của VM.

## Q239
- [1] 0 :: 0 là mức mặc định, không ưu tiên.
- [1] 1 :: 1 không phải giá trị của Expedited Forwarding.
- [1] 32 :: 32 là nhóm CS4, mức ưu tiên thấp hơn EF.
- [1] 63 :: 63 là giá trị DSCP lớn nhất, không phải EF.
- [2] DataExchangeHost.exe :: Tiến trình này hỗ trợ trao đổi dữ liệu giữa các ứng dụng.
- [2] lsass.exe :: lsass.exe xử lý đăng nhập và xác thực.
- [2] RdpSa.exe :: RdpSa.exe thuộc tính năng xem hoặc điều khiển phiên từ xa.
- [2] RdpSaProxy.exe :: RdpSaProxy.exe là thành phần trung gian của tính năng đó.

## Q240
- [1] Pool1 only :: Host pool chỉ là đối tượng logic, không backup được.
- [1] Disk1 and share1 only :: Dư share1. File share backup bằng Recovery Services vault.
- [1] P1-0 and Disk1 only :: Dư P1-0. Azure VM backup bằng Recovery Services vault.
- [1] P1-0 and share1 only :: Cả hai đều thuộc Recovery Services vault.
- [1] Pool1, P1-0, and Disk1 only :: Dư Pool1 và P1-0.
- [2] Disk1 only :: Backup riêng managed disk cần Backup vault.
- [2] Pool1 only :: Host pool không backup được.
- [2] Disk1 and share1 only :: Dư Disk1 và thiếu P1-0.
- [2] P1-0 and Disk1 only :: Dư Disk1 và thiếu share1.
- [2] Pool1, P1-0, and Disk1 only :: Dư Pool1 và Disk1, thiếu share1.

## Q241
- B :: Application Insights theo dõi ứng dụng do bạn viết, không ghi client của AVD.
- C :: VM insights đo CPU, bộ nhớ, đĩa của VM, không biết người dùng kết nối bằng client nào.
- D :: Activity log chỉ ghi thao tác quản lý tài nguyên như tạo hoặc xóa.

## Q242
- [1] Enable Application Insights :: Application Insights theo dõi ứng dụng, không phải nguồn dữ liệu của AVD Insights.
- [1] Deploy a SCOM Managed Instance :: SCOM Managed Instance là hệ thống giám sát khác.
- [2] The Azure Connected Machine agent :: Agent này dành cho máy ngoài Azure quản lý qua Azure Arc.
- [2] The Windows Azure VM Agent :: Agent này có sẵn trên VM Azure để chạy extension, không gửi log về workspace.

## Q243
- [1] Every hour :: Lịch dày nhất cho file share là mỗi 4 giờ.
- [1] Every eight hours :: Đặt được nhưng chưa phải mức dày nhất.
- [1] Every 12 hours :: Đặt được nhưng chưa phải mức dày nhất.
- [1] Every 24 hours :: Đặt được nhưng là mức thưa nhất.
- [2] Every hour :: Không có lịch backup VM mỗi giờ.
- [2] Every four hours :: Chỉ có ở Enhanced policy. Đáp án của đề tính theo Standard policy, mỗi ngày một lần.
- [2] Every eight hours :: Cũng chỉ có ở Enhanced policy.
- [2] Every 12 hours :: Cũng chỉ có ở Enhanced policy.

## Q244
- [1] WVDCheckpoints :: Bảng này ghi các mốc trong quá trình kết nối, không phải danh sách kết nối.
- [1] WVDManagement :: Bảng này ghi thao tác quản lý trên đối tượng AVD.
- [2] count :: Mỗi kết nối có nhiều dòng trạng thái nên count sẽ đếm trùng.
- [2] countif :: countif cần một điều kiện bên trong, và cũng đếm trùng dòng.

## Q245
- [+] Add the Azure Advisor recommendation digest. :: Bản tóm tắt này gửi khuyến nghị cho tài nguyên đang có trong Azure, không đánh giá RDS on-premises.
- [+] Install agents on the virtual machines that have the Pool3 prefix. :: Pool3 là hệ thống của văn phòng Paris. Đề hỏi Seattle, tức Pool2.
- [+] Create a Recovery Service vault. :: Vault này dùng cho backup và Site Recovery.

## Q246
- [1] Windows Server 2019 Datacenter – x64 Gen 1 :: Trusted launch cần Gen 2, không chạy trên Gen 1.
- [1] Windows Server 2019 Datacenter Server Core – x64 Gen 2 :: Server Core không có giao diện desktop cho người dùng.
- [1] Windows Server 2019 Datacenter with Containers – x64 Gen 1 :: Gen 1 không dùng được với Trusted launch, và container không cần cho đề này.
- [2] Windows 10 Pro N – x64 Gen 2 :: Windows 10 Pro N chỉ cho một phiên.
- [2] Windows 10 Enterprise – x64 Gen 2 :: Windows 10 Enterprise thường chỉ cho một phiên. Cần bản multi-session.
- [2] Windows 10 Enterprise 2019 LTSC – x64 Gen 1 :: Bản LTSC cũng chỉ cho một phiên.

## Q247
- [1] A private endpoint :: Private endpoint dành cho dịch vụ PaaS như Storage. Server1 là VM trong VNet khác.
- [1] A service endpoint :: Service endpoint cũng chỉ dành cho dịch vụ PaaS.
- [1] A VPN gateway :: VPN gateway nối được hai VNet nhưng phức tạp, thêm chi phí. Peering đi thẳng trên backbone.
- [2] A service endpoint :: storage1 ở East US còn VNet2 ở West US. Service endpoint không cho IP riêng trong VNet như private endpoint.
- [2] A VPN gateway :: VPN gateway nối với mạng khác, không nối tới storage account.
- [2] Virtual Network peering :: Peering nối hai VNet, còn storage1 không nằm trong VNet nào.

## Q249
- [1] The computer properties in Active Directory :: Thuộc tính của tài khoản máy không có đường dẫn roaming profile.
- [1] The HostPool1 properties :: Host pool không có mục đặt roaming profile.
- [1] The user properties in Active Directory :: Đặt được cho từng người, nhưng phải sửa từng tài khoản và áp dụng ở mọi máy họ đăng nhập.
- [1] User Configuration in Group Policy :: Đường dẫn roaming profile cho mọi người dùng của một máy nằm ở Computer Configuration.
- [1] User settings in Azure AD :: Mục này đặt quyền mặc định của người dùng trong tenant.
- [2] Computer Configuration in Group Policy :: Folder Redirection không có trong Computer Configuration.
- [2] The computer properties in Active Directory :: Tài khoản máy không có mục Folder Redirection.
- [2] The HostPool1 properties :: Host pool không có mục Folder Redirection.
- [2] The user properties in Active Directory :: Tài khoản người dùng có đường dẫn profile và home folder, không có Folder Redirection.
- [2] User settings in Azure AD :: Mục này không cấu hình thư mục Windows.

## Q250
- A :: Mục này hiện license gán cho người dùng, không phải license của VM.
- B :: Lệnh này kiểm tra developer license cho ứng dụng Windows.
- D :: Lệnh này cũng đọc được `LicenseType` nếu chọn đúng thuộc tính. Đáp án của đề chọn xem trong portal.

## Q251
- A :: VM application definition dùng để đóng gói ứng dụng, không phải image hệ điều hành.
- B :: Definition chỉ là phần khai báo, chưa chứa nội dung của Template1.
- D :: Specialized giữ nguyên tên máy và SID, các host mới sẽ trùng nhau.

## Q252
- A :: Thiếu phí per-user access cho người dùng ngoài, cùng storage và networking.
- B :: Thiếu phí per-user access. Người dùng Fabrikam không có license sẵn.
- C :: Thiếu storage và networking.
- D :: Phí per-user access chỉ thay cho license, không gồm hạ tầng Azure.

## Q253
- [1] For image version 0.0.1, set Exclude from latest to Yes. :: Loại 0.0.1 khỏi latest không giúp chọn nó. Mặc định vẫn là 0.0.2.
- [1] For image version 0.0.2, set Exclude from latest to Yes. :: Làm 0.0.1 thành mặc định cho mọi lần triển khai sau, ảnh hưởng rộng hơn mức cần.
- [2] On SH2, install the Azure Virtual Desktop agent. :: Đây cũng là cách thêm VM có sẵn vào pool về kỹ thuật. Đáp án của đề chọn thao tác từ Pool1.
- [2] On SH2, install the Azure Connected Machine agent. :: Agent này dành cho Azure Arc, không đưa host vào AVD.

## Q254
- B :: App attach gắn ứng dụng theo người dùng, nhưng đề yêu cầu cả hai app có sẵn trên mọi host.
- C :: RemoteApp chỉ publish app riêng lẻ. Người dùng full desktop vẫn thấy mọi app cài trên host.
- D :: RemoteApp streaming cũng cấp app riêng lẻ, không ẩn app trong phiên desktop.

## Q255
- [1] 0 :: Host pool phải nằm trong một subscription.
- [1] 2 :: Một subscription phục vụ được cả hai nhóm, thêm nữa chỉ tốn công quản lý.
- [2] A Microsoft 365 E1 license :: E1 không có quyền dùng Windows Enterprise trên AVD.
- [2] A Windows 365 Enterprise license :: Đây là license cho Cloud PC của Windows 365, không phải AVD.
- [2] Per-user access pricing :: Per-user access pricing chỉ dành cho người dùng ngoài tổ chức.
- [3] A Microsoft 365 E1 license :: E1 không có quyền dùng AVD.
- [3] A Microsoft 365 E5 license :: Đủ quyền nhưng quá đắt cho người dùng ngoài.
- [3] A Windows 365 Enterprise license :: Đây là license cho Windows 365, không phải AVD.

## Q256
- A :: Scaling plan bật tắt host, không ảnh hưởng độ ưu tiên gói tin.
- B :: Đổi sang VM mạnh hơn không giúp đánh dấu DSCP.
- D :: QoS chạy được trên Windows 10, không cần nâng cấp.

## Q257
- [1] Azure compute gallery :: Gallery là nơi lưu image đã tạo, không phải nơi chạy Image Builder.
- [1] Images :: Mục này liệt kê managed image có sẵn.
- [1] Templates :: Mục này lưu ARM template chung.
- [2] Group1 :: Group không chạy dịch vụ được.
- [2] Principal1 :: Image Builder dùng user-assigned managed identity, không dùng service principal tự tạo.
- [2] User1 :: Tài khoản người dùng không gán cho dịch vụ được.

## Q258
- A :: Storage account chứa share1 đã có.
- B :: share1 đã có.
- C :: Theo đề, backup Azure Files dùng Recovery Services vault.

## Q259
- A :: Public load balancer chia lưu lượng từ Internet, không nối mạng on-premises.
- C :: Loại này nối hai VNet với nhau.
- F :: Session host chỉ cần IP private để đi qua VPN.

## Q260
- A :: Khóa registry giữ được trong image, giúp host mới có sẵn cấu hình.
- C :: Subnet của VM nguồn không được lưu vào image.
- D :: FSLogix agent nên cài sẵn trong image.
- E :: Resource group của VM nguồn không ảnh hưởng tới host mới.

## Q261
- A :: Connection information không có mục cho biết host là Entra joined.
- B :: Device3 là máy Android, không có thiết lập RDP-Tcp.
- D :: RDP-Tcp là thiết lập phía máy nhận kết nối. Sửa trên Device1 không giúp nó đăng nhập vào host khác.

## Q263
- A :: Sub-resource global thuộc workspace, dùng cho bước khám phá feed ban đầu.
- B :: Provider này của Azure Image Builder.
- E :: Sub-resource feed thuộc workspace, dùng để tải danh sách tài nguyên.

## Q264
- A :: Application group dùng để cấp quyền dùng app, không có mục tính phí.
- B :: Không bật cho từng người. Người dùng ngoài được tính phí khi họ kết nối.
- C :: Session host không có mục này.
- D :: Host pool cũng không có mục này.

## Q265
- A :: Chỉ tạo một host pool, không đọc file template.
- B :: Tạo từng tài nguyên riêng, không triển khai cả template.
- C :: Tạo registration token cho host pool.

## Q266
- A :: Provider này dành cho AVD, không phải Image Builder.
- B :: Không cần tự tạo storage account để dùng Image Builder.
- C :: Gallery chỉ là một đích để lưu image, có thể tạo sau.

## Q267
- A :: Tắt public access chỉ làm sau khi private endpoint đã chạy, nếu không sẽ mất kết nối.
- C :: RDP Shortpath tối ưu đường truyền, không phải điều kiện của Private Link.
- D :: Service endpoint là cơ chế khác, không dùng cho host pool AVD.

## Q268
- A :: Role này cho dịch vụ quản lý VM, không cho người dùng đăng nhập.
- B :: Role này quản lý VM trong Azure nhưng không cấp quyền đăng nhập vào Windows.
- C :: Đăng nhập được nhưng có quyền admin trên VM, vượt mức cần.

## Q269
- A :: Theo đề, bản MSIX app attach cũ chưa hỗ trợ host Entra joined.
- C :: Đây là câu trả lời theo Microsoft Learn cho bản cũ. Đáp án của đề chỉ chọn AD DS, xem phần lưu ý.
- D :: Theo đề, Entra ID chưa được hỗ trợ ở bản cũ.
- E :: Theo đề, Entra ID chưa được hỗ trợ, và thiếu AD DS.
- F :: Đây là khả năng của bản app attach mới, không phải MSIX app attach cũ.

## Q270
- A :: Lệnh này xem trạng thái cấu hình DSC.
- C :: Lệnh này xem cấu hình dịch vụ khóa dùng cho gMSA.
- D :: Lệnh này xem trạng thái BranchCache.

## Q271
- A :: Broker của AVD do Microsoft quản lý, không cần tự cài.
- B :: Agent này dành cho máy quản lý qua Azure Arc.
- C :: Lệnh này tạo host pool mới, còn Pool1 đã có.

## Q272
- B :: Mất 3 node cùng lúc có thể mất cả ba bản sao của một phần dữ liệu.
- C :: 4 chỉ xét số phiếu quorum, bỏ qua việc dữ liệu chỉ có ba bản sao.
- D :: 5 node hỏng thì mất cả quorum.

## Q273
- A :: Security profile chỉ chọn mức bảo mật của giao thức SMB, không phải nguồn danh tính.
- B :: Cũng chỉ là lựa chọn giao thức SMB, thiên về tương thích client cũ.
- C :: Dành cho host join managed domain, còn host ở đây Entra joined.

## Q274
- A :: Active-active chạy song song hai region nên chi phí cao hơn.
- B :: Backup giúp khôi phục dữ liệu, không cho phép chuyển qua lại có kiểm soát giữa hai region.
- D :: Đổi loại vault vẫn chỉ là backup, không phải failover.

## Q275
- B :: Intune quản lý máy đã có, không tạo VM trong Azure.
- C :: Autopilot thiết lập thiết bị người dùng mới, không tạo session host.
- D :: Runbook làm được nhưng phải tự viết và bảo trì script, tốn công hơn.

## Q276
- A :: Thiếu storage1. StorageV2 cũng có Azure Files.
- C :: Dư storage3. BlockBlobStorage không có file share.
- D :: Dư storage4. Tài khoản này ở West US, xa host pool ở East US.
- E :: Dư storage3 (không có file share) và storage4 (khác region).

## Q277
- A :: RDP Properties chỉ có tác dụng khi người dùng kết nối, không giúp join domain.
- B :: Subnet mặc định đã đủ để đặt VM, không quyết định DNS server.
- C :: VPN01 đã nối tới on-premises. Vấn đề là VM chưa biết hỏi DNS nào để tìm domain.

## Q278
- B :: Scaling plan bật tắt host, không thêm host mới.
- C :: Host đăng ký bằng registration key, không dùng chứng chỉ riêng.
- D :: Các host cũ không cần tắt khi thêm host mới.

## Q279
- A :: Người tiếp theo vẫn vào Host1 hoặc Host2 vì còn 5 chỗ trống.
- B :: Sau 3 người vẫn còn 2 chỗ trống.
- C :: Người thứ 5 vừa lấp đầy hai host. Phải có người thứ 6 thì Host3 mới được bật.
- E :: Người thứ 6 đã làm Host3 bật, không cần tới 10.

## Q280
- [1] sysprep /audit /reboot :: Lệnh này vào chế độ audit để cài thêm phần mềm, không generalize máy.
- [1] sysprep /generalize /restart /oobe :: Khởi động lại sau khi generalize sẽ chạy phần thiết lập lần đầu và làm mất trạng thái sẵn sàng để capture.
- [2] Create a new image version 0.0.2 on IMG1. :: IMG1 là Gen1 và security type Standard, không nhận VM Gen2 Trusted launch.
- [2] Create a new image version 0.0.3 on IMG2. :: IMG2 đúng Gen2 nhưng security type là Standard, không khớp Trusted launch.

## Q281
- [1] Hibernate :: Hibernate lưu trạng thái VM để chạy tiếp, không tạo image.
- [1] Stop :: Stop chỉ tắt VM.
- [2] Reset :: Reset không phải trạng thái hệ điều hành của image.
- [2] Specialized :: Specialized giữ nguyên tên máy, nên các host mới bị trùng tên.

## Q282
- B :: Thừa một Bastion, vì các VNet đã peering với nhau.
- C :: Một Bastion cho mỗi VNet là không cần khi đã có peering.
- D :: 4 là đếm theo số subnet. Bastion phục vụ cả VNet và các VNet được peering.

## Q283
- A :: Thiếu Pool2 và Pool3, cả hai hệ điều hành này cũng được hỗ trợ.
- B :: Thiếu Pool3. Windows Server 2022 có hỗ trợ.
- C :: Thiếu Pool2. Windows 10 Enterprise multi-session có hỗ trợ.
- E :: Dư Pool4. Windows Server 2019 không hỗ trợ Entra Kerberos cho Azure Files.

## Q284
- [+] SAS1 :: SAS dùng cho truy cập REST, không làm mật khẩu SMB được.
- [+] share1 :: share1 là tên share, đã có trong đường dẫn UNC.
- [+] SubID1 :: Subscription ID không tham gia xác thực SMB.

## Q285
- [1] Max session limit :: Theo đáp án của đề thì không chọn mục này, dù cả hai đều là thuộc tính của host pool. Xem phần lưu ý.
- [1] Virtual machine location :: Đáp án của đề không chọn mục này, nhưng khi thêm VM thì vị trí VM nằm trong phần nhập được. Xem phần lưu ý.
- [2] the virtual machine location :: Vị trí VM chỉ quyết định region, không mở truy cập từ Internet.
- [2] the virtual network :: VNet đã chọn sẵn. Cổng vào mới là thứ đang đặt None.

## Q286
- B :: 2 TB vẫn nằm trong giới hạn đĩa hệ điều hành của Azure cho Gen 1.
- D :: Đĩa differencing phụ thuộc đĩa cha, Azure không nhận.
- E :: Azure vẫn hỗ trợ VM Gen 1.

## Q287
- [+] Per-user access pricing :: Per-user access pricing chỉ dành cho người dùng ngoài, còn hai người này là nội bộ.
- [+] Windows 365 Enterprise :: Đây là license cho Cloud PC, không phải AVD.

## Q288
- [+] Assign the Storage File Data SMB Share Reader role to users and grant permissions. :: Role Reader chỉ đọc, không ghi được profile.
- [+] Enable Microsoft Entra Kerberos authentication for share1. :: Entra Kerberos dành cho host Entra joined hoặc hybrid. Host ở đây join Entra Domain Services.
- [+] Enable the Microsoft Entra Kerberos identity source for share1. :: Cũng là Entra Kerberos, sai nguồn danh tính với loại host này.

## Q289
- B :: Thuộc tính này bật hoặc tắt CredSSP, không cho client biết host là Entra joined.
- C :: Thuộc tính này không giải quyết việc đăng nhập bằng tài khoản Entra.
- D :: Thuộc tính này quyết định xử lý thế nào khi không xác minh được danh tính server.

## Q290
- A :: Dư Pool3 vì là personal, và thiếu Pool4.
- C :: Cả hai pool này đều là personal.
- D :: Dư Pool2, Pool3 (personal) và thiếu Pool4.
- E :: Dư Pool2 và Pool3 vì là personal.

## Q291
- [1] Remote Desktop Connection Broker :: Broker của AVD do Microsoft quản lý.
- [1] Remote Desktop Gateway :: Gateway của AVD cũng do Microsoft quản lý.
- [1] Remote Desktop Web Access :: Web client của AVD do Microsoft cung cấp, không cần RD Web Access.
- [2] The host pool name :: Agent nhận biết host pool qua registration key, không hỏi tên pool.
- [2] The X509.3 certificate :: Agent không yêu cầu chứng chỉ khi cài.
- [2] User credentials :: Agent không đăng ký bằng tài khoản người dùng.

## Q292
- [1] Client device only :: RemoteApp chạy trên session host, nên OneDrive ở máy client không phục vụ phiên này.
- [1] Client device and session hosts :: Phần cài trên client là thừa.
- [2] Client device only :: Registry của máy client không ảnh hưởng tới phiên từ xa.
- [2] Client device and session hosts :: Phần cấu hình trên client là thừa.

## Q293
- A :: Owner được gán cho service principal của dịch vụ AVD, không phải cho Admin1, nên quyền của Admin1 không thay đổi.

## Q294
- B :: Owner có toàn quyền trên Sub1, gồm quyền sửa host pool và scaling plan, nên Admin1 gán được.

## Q295
- A :: User Access Administrator chỉ quản lý việc gán role, không thêm quyền sửa host pool hay scaling plan.

## Q296
- A :: Thiếu storage4. Premium file shares cũng là Azure Files.
- B :: Thiếu storage1. GPv2 standard cũng có Azure Files.
- D :: Dư storage2 (page blobs), storage3 (block blobs) và thiếu storage1.
- E :: Dư storage2 và storage3 vì không có file share.

## Q297
- A :: Role được gán cho service principal của dịch vụ AVD, không phải cho Admin1.

## Q298
- [+] az bicep install :: Lệnh này cài Bicep CLI. Azure CLI tự cài khi cần, nên không nằm trong chuỗi của đề.
- [+] az bicep publish :: Lệnh này đưa module lên registry để chia sẻ, không triển khai.
- [+] az desktopvirtualization hostpool create :: Lệnh này chỉ tạo một host pool, không dùng file Bicep.

## Q299
- A :: Workspace chỉ hiển thị tài nguyên, không có thiết lập này.
- B :: Thiết lập này không nằm trên từng VM.
- C :: P1-0 và P1-1 nhận thiết lập từ host pool, không bật riêng được.

## Q300
- B :: Thuộc tính này bật SSO bằng Entra. Client mới dùng được, nhưng đáp án của đề chọn cách nhập tài khoản với targetisaadjoined.
- C :: Thuộc tính này chỉ xử lý trường hợp không xác minh được danh tính server.
- D :: Thuộc tính này chỉ quyết định hỏi mật khẩu một hay nhiều lần khi đi qua gateway.

## Q301
- B :: Custom image template chạy bằng Image Builder, không dùng Automation account.
- C :: Profile container lưu dữ liệu người dùng, không liên quan tới tạo image.
- D :: Workbook là báo cáo trong Azure Monitor.

## Q302
- [+] Create a custom script to build an image template. :: Không cần tự viết script. Custom image template có sẵn tùy chọn cho time zone redirection và Storage Sense.

## Q303
- [1] Remote Desktop Connection :: mstsc cũng hỗ trợ nhiều màn hình. Đáp án của đề chọn Remote Desktop app, xem phần lưu ý.
- [1] Windows App :: Windows App hiện cũng hỗ trợ nhiều màn hình. Đáp án của đề không chọn, xem phần lưu ý.
- [2] The Remote Desktop app :: Remote Desktop app hiện cũng hỗ trợ camera redirection. Đáp án của đề không chọn, xem phần lưu ý.
- [2] Windows App :: Windows App hiện cũng hỗ trợ camera redirection. Đáp án của đề không chọn, xem phần lưu ý.

## Q307
- B :: Dư Host2. Windows Server cần Defender for Servers, không nằm trong Microsoft 365 E5.
- C :: Cả hai đều chạy Windows Server nên cần Defender for Servers.
- D :: Dư Host2 và Host3 vì chạy Windows Server.

## Q308
- A :: Premium thêm kiểm tra TLS và IDPS, không cần cho việc định tuyến qua firewall.
- B :: NAT Gateway là một đường ra Internet khác, làm lưu lượng không đi theo ý muốn qua FW1.
- C :: DNS Proxy giúp rule FQDN hoạt động đúng nhưng không tự đổi đường đi. Đáp án của đề chọn D, xem phần lưu ý.

## Q309
- A :: 15 chỉ là sức chứa của Pool2 hoặc Pool3.
- B :: 23 là tổng số session host, không phải số người.
- C :: 45 là thiếu 15 người của personal host pool.

## Q310
- A :: Load balancing không đặt cho từng session host.
- B :: Max session limit và load balancing là thuộc tính của pool, không có ở từng host.
- C :: Scaling plan quyết định khi nào bật tắt host, đề chỉ cần cấu hình cố định của pool.

## Q311
- B :: Compact chỉ giảm kích thước file, không đổi định dạng.
- C :: Đĩa differencing phụ thuộc đĩa cha, Azure không nhận.
- E :: Merge dùng để gộp đĩa differencing vào đĩa cha, ở đây không có.

## Q312
- [+] Azure File Sync :: Dịch vụ này đồng bộ Windows file server với Azure Files. Nó không giữ profile FSLogix đồng thời ở hai region.
- [+] Azure Front Door :: Dịch vụ này phân phối ứng dụng web, không điều hướng phiên AVD hay sao chép profile.
- [+] One host pool that contains session hosts in both the East US Azure region and the West US Azure region :: Trộn hai region trong một pool khiến người dùng có thể vào host ở region xa, và không tách được phần dự phòng.
- [+] Two host pools that each contains session hosts in the East US Azure region :: Cả hai pool đều ở East US, region này hỏng thì mất hết.

## Q313
- B :: Gateway này cho Power BI và Logic Apps lấy dữ liệu on-premises, không nối mạng cho session host.
- C :: Mục này chỉ chọn truy cập AVD qua public hay private endpoint.
- D :: P2S nối từng máy riêng lẻ, không nối cả mạng.

## Q314
- [1] Automatic :: Automatic là kiểu gán desktop trong personal host pool, không phải loại pool.
- [1] Direct :: Direct cũng là kiểu gán desktop, không phải loại pool.
- [1] Personal :: Personal chỉ một người mỗi host, còn case cần 15 phiên mỗi host.
- [2] Automatic :: Automatic không phải thuật toán cân bằng tải.
- [2] Breadth-first :: Breadth-first chia đều phiên, trái yêu cầu dồn đầy một host trước.

## Q315
- A :: Áp dụng cả thư mục gốc là quá rộng, người tạo sẽ có thêm quyền trên thư mục chung.
- C :: Chỉ thư mục gốc thì người dùng không có quyền trên thư mục profile của mình.
- D :: Thiếu thư mục con, trong khi mỗi profile nằm trong một thư mục riêng.

## Q316
- A :: Một endpoint connection chỉ phục vụ một host pool.
- B :: Hai endpoint vẫn thiếu một trong ba host pool.
- D :: Endpoint tạo theo host pool, không theo từng session host.

## Q317
- [1] Dynamically expanding VHD :: Đúng định dạng VHD nhưng Azure cần fixed size.
- [1] Fixed-size VHDX :: Đúng fixed size nhưng Azure cần VHD, không nhận VHDX.
- [2] Azure Container Registry :: Container Registry lưu container image, không lưu đĩa VHD.
- [2] Azure Files :: Azure tạo image từ VHD nằm trong Blob Storage, không đọc từ file share.

## Q318
- A :: 2 TB vẫn nằm trong giới hạn đĩa hệ điều hành.
- C :: Đĩa differencing phụ thuộc đĩa cha, Azure không nhận.
- E :: Windows 11 cần Gen 2, đổi về Gen 1 sẽ không chạy đúng yêu cầu.

## Q319
- B :: Service endpoint đưa lưu lượng từ subnet tới Storage qua backbone của Microsoft, nên giải pháp đạt yêu cầu.

## Q320
- A :: Thiếu Pool3, pool này cũng là pooled.
- B :: Pool2 là personal, không có load balancing.
- C :: Dư Pool2 (personal) và thiếu Pool3.
- E :: Dư Pool2 vì là personal.

## Q321
- A :: Bật identity cho VM giúp nó truy cập tài nguyên Azure, không làm việc xác thực domain nhanh hơn.
- B :: Managed domain là một domain khác với litware.com, trong khi máy của Litware join domain on-premises.
- D :: RODC chỉ đọc, các thao tác ghi như join domain vẫn phải về DC ghi được ở xa.

## Q322
- A :: storage2 là StorageV2 Premium, chỉ hỗ trợ page blob nên không có file share.
- B :: storage4 là StorageV1 Premium, cũng chỉ hỗ trợ page blob.
- C :: storage3 là BlobStorage, không có file share.

## Q323
- [1] Caching configuration of DNS resolvers in the Boston office :: Văn phòng Boston đã phân giải trực tiếp ra Internet. Chỗ chậm là Chennai phải hỏi qua Boston.
- [1] DNS resolvers in the Boston office to use the ISP's DNS servers as forwarders :: Sửa ở Boston không bỏ được chặng Chennai qua Boston.
- [2] Virtual Desktop Optimization Tool :: Công cụ này tinh chỉnh Windows để nhẹ hơn, không đo độ trễ.
- [2] Connection troubleshooting in Azure Network Watcher :: Tính năng này kiểm tra kết nối từ tài nguyên trong Azure, không đo từ người dùng tới các region AVD.

## Q324
- [1] Admin2 only :: Thiếu Admin4. Host Pool Contributor tạo được host pool.
- [1] Admin1, Admin2, and Admin4 only :: Dư Admin1. Virtual Machine Contributor không có quyền trên đối tượng AVD.
- [1] Admin2, Admin3, and Admin4 only :: Dư Admin3. Session Host Operator chỉ quản lý session host.
- [1] Admin1, Admin2, Admin3, and Admin4 :: Dư Admin1 và Admin3.
- [2] Admin1 and Admin3 only :: Admin1 và Admin3 là tài khoản cloud-only, không có trong domain contoso.com.
- [2] Operator1 and Admin1 only :: Dư Admin1 vì là tài khoản cloud-only.
- [2] Operator1 and Operator3 only :: Dư Operator3. Server Operators quản lý server, không phải nhóm được giao việc join máy vào domain.
- [2] Operator1, Operator2, and Operator3 :: Dư Operator2 và Operator3. Đáp án của đề chỉ tính Domain Admins.

## Q325
- [1] 5 :: 5 là số VM, chưa nhân với 7 phiên mỗi host.
- [1] 7 :: 7 là giới hạn của một host.
- [1] 15 :: 15 không khớp phép tính 5 host × 7 phiên.
- [1] 70 :: 70 gấp đôi sức chứa thật.
- [2] 2 :: Depth-first dồn 5 phiên vào một host vì host đó chứa được 7.
- [2] 3 :: Chỉ cần thêm host khi host đầu đã đủ 7 phiên.
- [2] 4 :: Nhiều hơn mức cần, một host đã đủ cho 5 phiên.
- [2] 5 :: 5 host là kiểu breadth-first, mỗi host một phiên. Pool4 dùng depth-first.

## Q326
- A :: StorageV2 Premium chỉ hỗ trợ page blob, không có file share.
- B :: StorageV1 Premium cũng chỉ hỗ trợ page blob.
- C :: BlobStorage không có file share.

## Q327
- A :: Service endpoint nối tới dịch vụ PaaS, không giúp tìm domain controller.
- B :: VNET4 đã có address space đủ để đặt host.
- D :: IAM cấp quyền quản lý VNet, không giúp VM phân giải tên domain.
- E :: VNET4 đã peering với các VNet khác, trong đó có VNET1 chứa domain controller.

## Q328
- B :: Đây chỉ là một phần cấu hình của NSG hoặc firewall, chưa phải giải pháp hoàn chỉnh.
- C :: Infrastructure rules là các rule mặc định của Azure Firewall cho dịch vụ nền tảng, không phải nơi khai báo lưu lượng AVD.
- D :: Session host dùng reverse connect, lưu lượng cần kiểm soát là chiều ra.
- F :: Một firewall chỉ nằm ở một region. Litware có host ở East US và South India, đi vòng sẽ tăng độ trễ.

## Q329
- A :: RSAT là công cụ quản trị RDS, session host không cần.
- B :: Agent cần registration token khi cài, Microsoft khuyến cáo không đưa vào image.
- C :: Agent giám sát này đã ngừng hỗ trợ và case không yêu cầu.

## Q330
- A :: Lệnh này sửa host đã đăng ký, còn ở đây chưa có host.
- B :: Lệnh này thuộc API Management, không liên quan AVD.
- C :: Lệnh này join VM vào domain, là bước sau khi đã có VM.

## Q331
- A :: Role này chỉ quản lý session host, không sửa được RDP Properties của host pool.
- C :: Role này chỉ quản lý phiên như gửi tin nhắn, đăng xuất người dùng.
- D :: Sửa được, nhưng có quyền trên toàn bộ AVD nên vượt mức cần.

## Q332
- [1] Admin2 only :: Thiếu Admin4. Host Pool Contributor cũng tạo được host pool.
- [1] Admin1, Admin2, and Admin4 only :: Dư Admin1. Virtual Machine Contributor không có quyền trên đối tượng AVD.
- [1] Admin2, Admin3, and Admin4 only :: Dư Admin3. Session Host Operator chỉ quản lý session host.
- [1] Admin1, Admin2, Admin3, and Admin4 :: Dư Admin1 và Admin3.
- [2] Admin1 and Admin3 only :: Admin1 và Admin3 là tài khoản cloud-only, không có trong domain contoso.com.
- [2] Operator1 and Admin1 only :: Dư Admin1 vì là tài khoản cloud-only.
- [2] Operator1 and Operator3 only :: Dư Operator3. Server Operators quản lý server, không phải nhóm được giao việc join máy vào domain.
- [2] Operator1, Operator2, and Operator3 :: Dư Operator2 và Operator3. Đáp án của đề chỉ tính Domain Admins.

## Q333
- A :: Đổi sang Azure AD join là thay cả kiến trúc danh tính, không phải tối ưu việc xác thực với domain hiện có.
- B :: Managed domain là một domain khác với litware.com.
- D :: RODC chỉ đọc, các thao tác ghi vẫn phải về DC ở xa.

## Q334
- [+] Sign in to VM1 as CloudAdmin1. :: CloudAdmin1 chỉ có trên cloud, không có tài khoản trong domain nên không join storage account vào AD được.

## Q335
- A :: Role này quản lý host pool, case không giao việc này cho Admin1.
- B :: Có thêm quyền sửa app group, trong khi Admin1 chỉ cần xem.
- E :: Role này cho phép gán quyền cho người khác, vượt mức cần.

## Q336
- [1] Azure Virtual Desktop Azure Resource Manager Provider :: App này dành cho resource provider, dùng khi quản lý AVD qua Azure Resource Manager, không phải khi người dùng kết nối.
- [1] Azure Virtual Desktop Client :: Đây là app của phần mềm client. Policy cần nhắm vào dịch vụ Azure Virtual Desktop.
- [2] Persistent browser session :: Giữ đăng nhập sau khi đóng trình duyệt, ngược với yêu cầu xác thực lại.
- [2] Use app enforced restrictions :: Chỉ dùng với Exchange Online và SharePoint, không đặt được thời hạn 8 giờ.

## Q337
- A :: Admin2 không được giao quản lý host pool.
- C :: Quản lý workspace là việc của Admin1 trong case.
- D :: Chỉ xem, trong khi Admin2 phải quản lý app group.

## Q338
- A :: Workspace không có RDP Properties.
- B :: MontrealUsers là OU chứa người dùng trong AD, không phải tài nguyên AVD.
- C :: Application group không có thiết lập device redirection riêng.

## Q339
- B :: Module này quản lý triển khai RDS, script chuyển đổi không cần.
- C :: Module này cài role và feature của Windows Server, script chuyển đổi không yêu cầu.

## Q340
- A :: Danh sách này chỉ loại khỏi Office Container, profile container vẫn áp dụng.
- C :: Registry này áp dụng cho mọi người trên host, không riêng Admin1.
- D :: Nhánh này dành cho Office Container.

## Q341
- A :: Đổi loại tài khoản chưa tạo ra bản sao ở region thứ hai.
- B :: Sao chép sang region khác của Azure Storage là không đồng bộ, trái yêu cầu của case.
- C :: Site Recovery bảo vệ VM, không bảo vệ file share chứa profile.

## Q342
- A :: Automation task chỉ có một số việc đơn giản dựng sẵn, không phải giải pháp mà đề chọn cho cả nhóm VM.
- B :: Auto-shutdown chỉ tắt VM theo giờ, không bật lại vào đầu giờ làm việc.
- C :: Service Health chỉ báo sự cố và bảo trì của Azure.

## Q343
- A :: Azure Disk Encryption mã hóa đĩa, không mã hóa bộ nhớ đang dùng, nên VM1 vẫn không phải confidential VM.
- C :: File Integrity Monitoring chỉ theo dõi thay đổi của file. VM1 vẫn là VM thường.
- D :: BitLocker chỉ mã hóa đĩa dữ liệu, không biến VM1 thành confidential VM.

## Q344
- B :: SAS không dùng được cho kết nối SMB của FSLogix, và ai có chuỗi SAS cũng truy cập được.
- C :: Managed identity của VM phải có role Storage File Data SMB MI Admin, tức quyền quản trị trên mọi file. FSLogix mặc định cũng truy cập bằng danh tính người dùng.
- D :: Access key cho toàn quyền trên cả storage account, trái với yêu cầu ít quyền.

## Q345
- [1] Authentication context :: Dùng để gắn yêu cầu cho một phần dữ liệu hay hành động trong app, không chọn được app AVD.
- [1] User actions :: Chỉ có các việc như đăng ký thông tin bảo mật hoặc đăng ký thiết bị.
- [2] Sign-in risk level :: Lọc theo mức rủi ro của lần đăng nhập, không phân biệt được trình duyệt với app.
- [2] User risk level :: Lọc theo rủi ro của tài khoản, cũng không phân biệt được trình duyệt.
- [3] Require approved client app :: Áp cho app trên thiết bị di động, trong khi người dùng ở đây dùng trình duyệt.
- [3] Require token protection for sign-in sessions :: Chống đánh cắp token, không bắt người dùng xác thực bằng Authenticator.

## Q346
- A :: Universal Print phân quyền cho người dùng và máy in, không gán role cho service principal của AVD.
- C :: Insights đọc dữ liệu từ Log Analytics. Người xem cần quyền đọc, service principal của AVD thì không.
- E :: Chuyển hướng thiết bị đặt bằng RDP Properties, không cần gán role nào.

## Q347
- [1] dism.exe :: DISM quản lý image Windows (WIM) và tính năng của Windows, không giải nén gói MSIX thành image app attach.
- [1] expand.exe :: Chỉ giải nén file .cab, không tạo được image app attach.
- [1] msiexec.exe :: Dùng để cài gói MSI, không xử lý gói MSIX.
- [2] VHD :: App attach có hỗ trợ, nhưng Microsoft khuyên không dùng. Hiệu năng kém hơn CIM.
- [2] VHDX :: Dùng được, nhưng tốn CPU, bộ nhớ và gắn chậm hơn CIM trên Windows 11.
- [2] WIM :: App attach không hỗ trợ WIM.

## Q348
- [1] Tablet only :: Thiếu điện thoại và laptop. Windows App có bản cho Android và macOS.
- [1] Tablet and phone only :: Thiếu laptop. Windows App có bản cho macOS.
- [1] Tablet and laptop only :: Thiếu điện thoại. Windows App có bản cho Android.
- [2] Tablet only :: Thiếu laptop. Web client chạy được trên trình duyệt của macOS.
- [2] Tablet and phone only :: Web client không hỗ trợ điện thoại, và phương án này còn thiếu laptop.
- [2] Tablet, phone, and laptop :: Dư điện thoại. Learn ghi web client chưa hỗ trợ thiết bị di động.

## Q349
- B :: Conditional Access kiểm soát việc đăng nhập vào dịch vụ, không ẩn được một app trên một host.
- C :: Ẩn App1 trên Host1 thì User1 mất App1 đúng ở host cần dùng, còn Host2 vẫn mở được.
- D :: Loại trừ trong profile container chỉ quyết định thư mục nào được lưu vào profile, không chặn mở app.

## Q350
- A :: Win32 Content Prep Tool đóng gói app thành .intunewin cho Intune, không tạo gói MSIX.
- B :: Windows SIM dùng để soạn file trả lời (unattend.xml) khi cài Windows.
- C :: Windows Package Manager (winget) cài app từ kho, không đóng gói app thành MSIX.

## Q351
- B :: Entra ID P2 cho các tính năng danh tính như PIM, không có quyền dùng Windows.
- C :: Microsoft 365 F3 có quyền dùng AVD, nhưng là gói gồm cả Office và Intune, thừa so với phần còn thiếu.
- D :: RDS CAL dành cho session host chạy Windows Server. Ở đây máy chạy Windows 11.

## Q352
- B :: Không có lệnh này trong module Az.DesktopVirtualization. Sửa host pool dùng Update-AzWvdHostPool.
- C :: Đây là kiểu tên lệnh của AVD classic (Rds), không dùng cho AVD hiện nay.
- D :: Sửa thuộc tính của cả host pool, không gán được một host cho một người dùng.

## Q353
- B :: Windows 11 Enterprise chỉ cho một phiên mỗi máy, không chạy được 5 phiên đồng thời.
- C :: Windows Server chạy được nhiều phiên nhưng phải mua thêm RDS CAL.
- D :: Windows 11 Pro chỉ một phiên và không nằm trong các OS được hỗ trợ cho session host.

## Q354
- [1] Desktop Virtualization Session Host Operator :: Role này quản lý session host, không gán được người dùng vào app group.
- [1] Desktop Virtualization User Session Operator :: Role này quản lý phiên của người dùng, không gán được quyền.
- [1] Privileged Role Administrator :: Role này gán các role của Entra ID, không gán role Azure trên app group.
- [2] Desktop Virtualization Application Group Contributor :: Quản lý app group, không đăng xuất được phiên.
- [2] Desktop Virtualization Host Pool Contributor :: Quản lý cấu hình host pool, không phải thao tác trên phiên người dùng.
- [2] Desktop Virtualization Session Host Operator :: Xem, xóa session host và đổi drain mode. Muốn đăng xuất người dùng thì cần User Session Operator.

## Q355
- [1] As an Azure Blob Storage container :: FSLogix cần share SMB. Blob chỉ dùng được với Cloud Cache.
- [1] On a Storage Spaces Direct storage volume :: Phải tự dựng và quản lý cụm VM, trái với yêu cầu ít công quản trị.
- [2] Azure Files identity-based authentication :: Đây là cách xác thực vào share, không làm đăng nhập nhanh hơn.
- [2] Azure File Sync cloud tiering on the session hosts :: File Sync đồng bộ Windows file server với Azure Files, không dùng để tăng tốc profile trên session host.

## Q356
- A :: Load balancer không điều phối phiên AVD. Việc đó do dịch vụ AVD làm.
- C :: Site Recovery là mô hình active-passive: VM ở region phụ chỉ chạy sau khi failover.
- D :: Tạo host pool thứ hai thì phải publish và gán người dùng lại, và người dùng thấy thêm mục trùng trong client. Learn khuyên tách workspace cho mô hình này, trong khi đề chỉ cho một workspace.

## Q357
- A :: Scaling plan bật tắt host, không ảnh hưởng độ ưu tiên gói tin.
- B :: Đổi sang VM mạnh CPU hơn không giúp đánh dấu DSCP.
- D :: VM HPC dành cho tính toán nặng, không liên quan QoS.

## Q358
- A :: Profile container giúp profile đi theo người dùng qua nhiều máy, không giữ họ ở một máy.
- B :: Load balancing chia phiên mới cho các máy, nên có thể vào máy khác mỗi lần.
- D :: Pool Pooled là máy dùng chung, không gán cố định.

## Q359
- A :: StorageV2 Premium chỉ có page blob, không có Azure Files.
- C :: FileStorage Premium chứa được profile nhưng đắt hơn, trong khi đề yêu cầu giảm chi phí.
- D :: BlockBlobStorage chỉ có blob, không có file share.

## Q360
- A :: Storage Spaces Direct phải tự dựng, tự quản lý và tự lo sao chép giữa các region.
- B :: FSLogix cần share SMB. Blob chỉ dùng được với Cloud Cache.
- C :: NetApp Files sao chép giữa các region được, nhưng phải tự cấu hình replication và tốn công quản lý hơn.

## Q361
- A :: Tạo VM mới từ image là đủ, không cần sao chép VM đang chạy.
- B :: Session host kết nối ra dịch vụ AVD, không cần nối VNet của hai region với nhau.
- D :: NSG không phải điều kiện để đăng ký vào host pool.

## Q362
- A :: Cài đặt ở đây áp cho các dịch vụ Microsoft 365 trên web, không áp cho phiên RDP.
- B :: Sửa registry bằng tay có thể làm được, nhưng dễ sai. Local Group Policy có sẵn đúng cài đặt này.
- C :: Session policy của Conditional Access điều khiển việc xác thực lại (sign-in frequency), không đăng xuất phiên Windows đang rảnh.

## Q363
- [1] Dynamically expanding VHD :: Đúng định dạng VHD nhưng Azure cần fixed size.
- [1] Fixed-size VHDX :: Đúng fixed size nhưng Azure cần VHD, không nhận VHDX.
- [2] Azure Container Registry :: Nơi lưu container image, không lưu đĩa VHD.
- [2] Azure Files :: Azure tạo image từ VHD nằm trong Blob Storage, không đọc từ file share.

## Q364
- B :: WebRTC Redirector phục vụ âm thanh và video của Teams, không liên quan ổ USB.
- C :: GPO trên session host chỉ cho phép hoặc chặn việc chuyển hướng. Ổ đĩa nào được đưa vào phiên thì đặt ở RDP Properties của host pool.
- D :: Client chỉ kết nối theo cài đặt của host pool. Host pool chưa cho chuyển hướng thì đổi client cũng không thấy ổ USB.
