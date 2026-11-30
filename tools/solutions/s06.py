# Lời giải Q216–Q245

X(216, """**Update Management** (Azure Automation, bản cũ) cần:
- **Log Analytics workspace** để lưu dữ liệu đánh giá cập nhật;
- **Azure Automation account** được liên kết với workspace để chạy deployment cập nhật.

Service Health, Application Insights và Network Watcher không liên quan. Hiện nay Update Management đã được thay bằng **Azure Update Manager**, không cần Automation/Log Analytics nữa.""", ["updmgr", "automation"])

X(217, """Chặn copy file giữa phiên AVD và máy tính = tắt **drive redirection** (và clipboard) trong **RDP Properties của HostPool1**. Chỉ cần sửa một chỗ, áp dụng ngay cho mọi kết nối.

Intune configuration profile cũng làm được (chính sách RDS trên session host), nhưng RDP Properties ít công hơn. Compliance policy và Conditional Access không chặn redirection.""", ["rdp"])

X(218, """**Azure Disk Backup** (backup managed disk bằng snapshot) dùng **Backup vault**:

1. **Tạo Backup vault.**
2. **Tạo backup policy và cấu hình backup** cho data disk.
3. **Cấp quyền cho managed identity của vault**: *Disk Backup Reader* trên disk, *Disk Snapshot Contributor* trên resource group chứa snapshot. Portal có nút *Grant missing permissions* ở bước validate của cấu hình backup.

Recovery Services vault backup cả VM, không backup riêng disk.""", ["backup"])

X(219, """Giống Q3:
- Device1 (Windows 10) và Device3 (Windows 10 IoT Enterprise) được Remote Desktop client hỗ trợ.
- Device2 (Windows 8.1) không còn được hỗ trợ.

→ **Device1 và Device3.**""", ["clients"])

X(220, """**Secure Boot** và **vTPM** là tính năng của **Trusted launch virtual machines** (VM Gen2). Khi tạo host pool, ở tab Virtual Machines, đặt **Security type = Trusted launch** và bật Secure boot, vTPM. Windows 11 cần TPM 2.0.

Mã hóa, managed identity hay NSG không bật được vTPM.""", ["security"])

X(221, """Exhibit: HP1-0 có **59 phiên**, ba host còn lại **0 phiên**, cả bốn đều Available và drain off. Broker dồn hết phiên vào một host → host pool **pooled dùng depth-first**. Nếu là breadth-first thì phiên đã được chia đều.

Cần phục vụ **60 phiên** và vẫn đủ chỗ khi **một host hỏng**. Còn 3 host thì mỗi host phải chứa được 60 / 3 = **20 phiên** → Max session limit = **20**. Giới hạn 15 không đủ khi mất một host, còn 30/60 làm host quá tải.""", ["lb", "terms"], warn="File gốc chọn \"breadth-first\". Exhibit cho thấy 59 phiên dồn vào một host trong khi các host khác trống, tức depth-first. Web chấm theo depth-first.")

X(222, """Azure Backup yêu cầu vault **cùng region** với tài nguyên:

- **FSLogix profile (Azure file share)** → **Recovery Services vault** cùng region West US → **Recovery1**.
- **Data disk** (Azure Disk Backup) → **Backup vault** cùng region → **Backup1**.

Recovery2 và Backup2 ở region khác.""", ["backup"])

X(223, """**Scaling plan** (autoscale) bật/tắt session host theo lịch và **theo số phiên/capacity threshold** của host pool pooled.

Load balancer, VM scale set và availability set không tích hợp với broker AVD.""", ["scaling"])

X(224, """Giống Q10: sửa **replication** của image version mới nhất trong SIG1, **thêm South India làm target region**. Các version mới về sau cũng được replicate sang cả hai region.""", ["imgver", "gallery"])

X(225, """**Azure Policy** có policy built-in *"Only approved VM extensions should be installed"* (audit/deny). Áp dụng ở cấp subscription/resource group cho mọi VM, ít công nhất.

ARM template chỉ dùng lúc triển khai. Windows Admin Center và Group Policy quản lý bên trong OS, không quản lý extension Azure.""", ["policy"])

X(226, """Case Contoso: **"Ensure that the Pool1 virtual machines only run during business hours"**. Theo đáp án gốc, dùng **Azure Automation** (runbook Start/Stop theo lịch) để bật/tắt các VM có prefix Pool1 theo giờ làm việc.

Hiện nay Microsoft khuyến nghị dùng **scaling plan** cho việc này.""", ["automation", "scaling"])

X(227, """Giữ profile khi **một region** hỏng, ít công quản trị → **FSLogix Cloud Cache** với `CCDLocations` trỏ tới **hai storage account ở hai region**. FSLogix ghi đồng thời lên cả hai, nên không cần failover thủ công.

- ZRS chỉ chống lỗi zone trong một region.
- ASR và Backup cần khôi phục thủ công.
- VHDLocations chỉ có một vị trí hoạt động.""", ["fscloudcache", "bcdr"])

X(228, """FSLogix cần **Azure file share** (SMB), nên chỉ tài khoản có Azure Files được chọn:
- storage1: StorageV2 Standard, **GRS**.
- storage5: StorageV2 Standard, **ZRS**.
- storage2: FileShares Premium, **LRS**.

storage3 (page blobs) và storage4 (block blobs) không có file share.

Theo độ dự phòng giảm dần GRS > ZRS > LRS: **storage1 → storage5 → storage2**.""", ["redundancy", "storefs"])

X(229, """Backup Azure Files dùng **Recovery Services vault cùng region** với storage account:

- Profile Pool1 (share1 / storage1, West US) → Vault1 (**East US**) → **No**.
- Profile Pool2 (share2 / storage2, West US) → Vault2 (Recovery Services, West US) → **Yes**.
- P3-0 (VM) → Vault4 là **Backup vault**, không hỗ trợ backup Azure VM → **No**.""", ["backup"])

X(230, """- **Bật host tự động khi nhu cầu tăng** = **scaling plan** (autoscale). Start VM on Connect chỉ bật khi có người kết nối vào host đang tắt.
- Dịch vụ AVD cần quyền bật VM: gán role cho service principal **Azure Virtual Desktop** ở **phạm vi subscription Sub1**. Trong các lựa chọn, đúng là *Desktop Virtualization Power On Contributor for Sub1*.

Ghi chú: scaling plan đầy đủ (cả tắt VM) dùng role *Power On Off Contributor*.""", ["scaling", "startvm"])

X(231, """**Start VM On Connect**: gán role **Desktop Virtualization Power On Contributor** cho service principal **Azure Virtual Desktop**. Phạm vi theo đáp án là **subscription (Sub1)**. Microsoft cho phép gán ở resource group hoặc subscription chứa session host, và portal gợi ý cấp subscription.

Các role Virtual Machine Login dùng để đăng nhập VM, không phải để bật VM.""", ["startvm"])

X(232, """QoS dựa trên **DSCP marking cho lưu lượng UDP thời gian thực**. Microsoft khuyến nghị bật **RDP Shortpath** (UDP), vì QoS chỉ phát huy tác dụng với luồng UDP trực tiếp. Lưu lượng TCP đi qua gateway không ưu tiên được hiệu quả.

Load balancing, scaling plan và tag không ảnh hưởng.""", ["shortpath"])

X(233, """Chất lượng khung hình (frame quality) đo bằng nhóm counter **RemoteFX Graphics**, ví dụ *Frame Quality*, *Frames Skipped/Second – Insufficient Network/Server/Client Resources*, *Average Encoding Time*.

Terminal Services và GPU Engine không có các chỉ số này.""", ["remotefx"])

X(234, """**Scheduled agent updates** cho phép đặt tối đa **2 maintenance window** (mỗi cửa sổ 2 giờ, theo ngày trong tuần). Nếu cập nhật thất bại, agent **thử lại tối đa 4 lần** trước khi chờ lần cập nhật kế tiếp.""", ["updates"])

X(235, """- **Pool1 (Trusted launch)**: backup VM Trusted launch bắt buộc dùng **Enhanced policy** của **Recovery Services vault**. **Backup vault không hỗ trợ backup Azure VM.**
- **Pool2 (Standard)**: dùng Recovery Services vault với **Standard hoặc Enhanced policy**.""", ["backup"], warn="File gốc chọn \"From Backup1, create a backup policy only\" cho Pool1. Backup vault không backup được Azure VM, và VM Trusted launch cần Enhanced policy trong Recovery Services vault. Web chấm theo Recovery1 + Enhanced policy.")

X(236, """**Không đạt.** Resource lock (CanNotDelete/ReadOnly) chỉ ngăn xóa hoặc sửa tài nguyên Azure, không ảnh hưởng broker gán phiên. Dùng **drain mode**.""", ["drain", "locks"])

X(237, """Scaling plan chỉ gán được cho host pool **cùng region** và **cùng loại host pool** (pooled/personal).

Pool1 là pooled ở East US → chỉ **SP2** (East US, Pooled).""", ["scaling"])

X(238, """Băng thông mạng tối đa của Azure VM **phụ thuộc vào kích thước VM**: mỗi size có *Expected network bandwidth* riêng. Đây là giới hạn cứng.

Accelerated Networking giảm độ trễ/CPU nhưng không vượt giới hạn của size. Số NIC không tăng tổng băng thông. RDP Shortpath tối ưu đường truyền RDP.""", ["sizes"])

X(239, """QoS policy cho RDP (theo hướng dẫn *Implement QoS for AVD*):

- **DSCP = 46** (Expedited Forwarding) cho lưu lượng thời gian thực.
- Chương trình gắn tag: **svchost.exe**. Dịch vụ RDS (TermService) chạy trong svchost, kèm cổng UDP 3390 của RDP Shortpath.""", ["shortpath"])

X(240, """- **Backup vault (Backup1)**: hỗ trợ **Azure Disk** (snapshot), blob, PostgreSQL… → **Disk1 only**.
- **Recovery Services vault (Recovery1)**: hỗ trợ **Azure VM** và **Azure Files** → **P1-0 và share1**.

Host pool là đối tượng logic, không backup được.""", ["backup"])

X(241, """Case Northwind yêu cầu: **"The client version and operating system used to connect to the session hosts must be logged."** Thông tin này nằm trong diagnostic **WVDConnections** (ClientOS, ClientVersion). **Azure Virtual Desktop Insights** hiển thị nó (trang *Clients*).

- Activity log chỉ ghi thao tác control plane trên tài nguyên Azure.
- VM insights đo hiệu năng VM.
- Application Insights dành cho ứng dụng web.""", ["insights", "diag"], warn="File gốc chọn D (activity log insights). Activity log không chứa phiên bản client và OS của người dùng. Dữ liệu này có trong diagnostic của AVD/AVD Insights. Web chấm theo A.", ans=["A"])

X(242, """Bật **AVD Insights** cần:
- **Log Analytics workspace** trong subscription;
- trên session host, **Azure Monitor Agent** (kèm data collection rule thu counter/event).

Thêm diagnostic settings cho host pool/workspace gửi về workspace đó. Log Analytics agent (MMA) đã ngừng hỗ trợ.""", ["insights"])

X(243, """- **Azure file share (profiles1)**: Azure Files backup (snapshot) cho phép lịch **nhiều lần mỗi ngày**, tối đa **6 lần/ngày, mỗi 4 giờ**.
- **Session host (Azure VM)**: theo đáp án gốc, tối đa **mỗi 24 giờ** (Standard policy, 1 lần/ngày).

Enhanced policy hiện cho phép backup VM theo giờ (mỗi 4 giờ).""", ["backup"])

X(244, """Bảng **WVDConnections** ghi mỗi kết nối (một `CorrelationId` cho mỗi kết nối, với nhiều trạng thái Started/Connected/Completed). Để đếm số lần kết nối mỗi ngày, dùng **`dcount(CorrelationId)`** theo `bin(TimeGenerated, 1d)`, tức đếm số CorrelationId khác nhau.

`count` sẽ đếm trùng các dòng trạng thái. WVDCheckpoints và WVDManagement là bảng khác.""", ["diag"])

X(245, """Case Contoso: trước khi chuyển RDS ở Seattle, phải có **khuyến nghị cấu hình dựa trên mức sử dụng hiện tại**. Công cụ **Azure Migrate + Lakeside SysTrack**:

1. **Tạo project trong Azure Migrate.**
2. **Đăng ký công cụ Lakeside** với project (Assessment tool).
3. **Cài agent Lakeside** trên các VM RDS Seattle (prefix **Pool2**) để thu dữ liệu sử dụng.""", ["bcdr"])
