# Lời giải Q306–Q342

X(306, """**Không đạt.** Peering nối **hai VNet** với nhau. Storage account không nằm trong VNet nào, nên peering không làm lưu lượng tới storage1 đi qua đường riêng.

Dùng **private endpoint** hoặc **service endpoint** cho Microsoft.Storage.""", ["filespe", "peering"])

X(307, """License **Microsoft 365 E5** bao gồm **Defender for Endpoint Plan 2** cho **hệ điều hành client** (Windows 10/11, kể cả Enterprise multi-session).

Bảo vệ **Windows Server** (Host2 Windows Server 2022, Host3 Windows Server 2019) cần **Microsoft Defender for Servers** (Defender for Cloud) hoặc license Defender for Servers/Business riêng.

→ **Host1 only.**""", ["defender"])

X(308, """Mô hình hub-spoke: FW1 ở VNet1 (hub), AVD ở VNet2 (spoke). Cách thông thường để đưa mọi lưu lượng ra qua FW1 là **UDR 0.0.0.0/0 → IP private của FW1** trên subnet của VNet2. Kèm theo đó là **application rule** cho FQDN tag *WindowsVirtualDesktop* để AVD không bị gián đoạn. Rule mạng dùng FQDN cần bật **DNS Proxy**.

Đáp án gốc là **Azure Route Server trong VNet2**, để quảng bá default route qua BGP mà không phải sửa UDR từng subnet.""", ["fwavd", "udr"], warn="Azure Firewall không chạy BGP để quảng bá route qua Route Server. Tài liệu \"Use Azure Firewall to protect AVD\" dùng UDR, rule FQDN và DNS Proxy. Đáp án D là của file gốc, nên cân nhắc lựa chọn DNS Proxy (C).")

X(309, """Exhibit:
- Pool1: 5 host × max **6** = 30.
- Pool2: 3 host × max **5** = 15.
- Pool3: **personal** 15 host × 1 người = 15.

Tổng = 30 + 15 + 15 = **60** người đồng thời. Load balancing không ảnh hưởng tổng sức chứa.""", ["lb", "terms"])

X(310, """Case Northwind: **mỗi host 15 phiên**, và **mỗi phiên mới vào một host cho tới khi đầy** (depth-first). Cả *Max session limit* lẫn *Load balancing algorithm* đều nằm trong **Properties của host pool**, không cấu hình theo từng session host.

Scaling plan có load balancing riêng theo từng giai đoạn, nhưng yêu cầu ở đây là cấu hình cố định của pool.""", ["lb", "hostpool"])

X(311, """Case Northwind: VM1 là Hyper-V **Gen 1**, đĩa **VHDX**, **dynamic**, 2 TB. Để upload lên Azure:
- **chuyển sang VHD**;
- **chuyển sang fixed size**.

Hai bước có thể làm bằng một lệnh `Convert-VHD -VHDType Fixed`. Compact, merge hay differencing không đáp ứng yêu cầu của Azure.""", ["customimage"])

X(312, """Case Northwind: giảm gián đoạn khi **region hỏng**, RTO nhỏ, ít công failover.

- **Thiết kế**: **mỗi region một host pool** (East US và West US). Một host pool không được chứa session host ở nhiều region.
- **Dịch vụ** (theo đáp án gốc): **Azure File Sync** để đồng bộ dữ liệu share phục vụ profile ở hai nơi.

Với profile FSLogix, Microsoft thường khuyến nghị **FSLogix Cloud Cache** hoặc sao chép profile sang region thứ hai.""", ["bcdr", "fscloudcache"])

X(313, """Case Northwind: **session host phải truy cập tài nguyên mạng on-premises** → **VPN Site-to-Site** giữa VNet1 và on-prem (hoặc ExpressRoute).

- P2S dành cho từng máy client.
- On-premises data gateway dùng cho Power BI/Logic Apps.
- Networking settings của host pool chỉ điều khiển public/private access của AVD.""", ["netconn"])

X(314, """Case Northwind: nhiều người dùng chung host (15 phiên/host) → **Pooled**. *"Mỗi phiên mới được gán cho một host cho tới khi đạt giới hạn"* → **Depth-first**.""", ["lb"])

X(315, """Quyền NTFS khuyến nghị cho share FSLogix:

- *Users* (nhóm người dùng AVD): **Modify**, chỉ **This folder only** (để tạo thư mục của mình).
- **CREATOR OWNER**: **Modify** trên **Subfolders and files only**. Người tạo thư mục profile có toàn quyền trên nội dung của chính mình, không lên thư mục gốc.
- Admin: Full control, This folder, subfolders and files.

Vì vậy CREATOR OWNER áp dụng ở **Subfolders and files only**.""", ["fsperm", "filesperm"], warn="File gốc chọn A (This folder, subfolders and files). Theo tài liệu FSLogix *Configure storage permissions*, CREATOR OWNER chỉ áp dụng cho Subfolders and files. Web chấm theo B.", ans=["B"])

X(316, """Exhibit có **3 host pool** (Pool1 East US, Pool2 West US, Pool3 East US). Mỗi host pool cần một private endpoint sub-resource **connection** cho lưu lượng RDP/agent.

Nếu muốn feed private thì thêm endpoint *feed* (mỗi workspace) và một *global*. Với lựa chọn của đề, tối thiểu là **3**, một cho mỗi host pool.""", ["privatelink"])

X(317, """Upload image Hyper-V lên Azure:
- **Convert sang Fixed-size VHD**: Azure không nhận VHDX/dynamic. Gen2 vẫn dùng được, chỉ cần định dạng VHD.
- **Lưu bằng Azure Blob Storage** (page blob), hoặc upload thẳng vào managed disk. Sau đó tạo image/image version từ VHD.

Azure Files không phải nơi lưu VHD để tạo image.""", ["customimage"])

X(318, """Windows 11 **Gen2**, VHDX dynamic 2 TB. Cần **đổi sang fixed** và **đổi sang VHD**.

Gen2 vẫn được Azure hỗ trợ (Windows 11 yêu cầu Gen2/TPM), nên không đổi về Gen1. Dung lượng 2 TB nằm trong giới hạn OS disk (Gen2 tối đa 4 TB).""", ["customimage"])

X(319, """**Đạt.** **Service endpoint** Microsoft.Storage trên subnet của VNet1 (cùng region East US với storage1). Lưu lượng từ session host tới storage1 đi theo **đường tối ưu trên backbone Microsoft**, và storage account có thể giới hạn chỉ cho phép subnet này.""", ["filespe"])

X(320, """Load balancing chỉ có ở host pool **Pooled**: **Pool1** (Windows 11 multi-session) và **Pool3** (Windows Server 2025, pooled).

Pool2 là personal.""", ["lb"])

X(321, """Case Litware: **giảm độ trễ xác thực host trong mỗi region**. Session host join **AD on-prem**, nên đặt **domain controller (ghi được) của litware.com** trên Azure VM ở mỗi region, và tạo **Active Directory site** (với subnet của VNet) cho mỗi region. Nhờ vậy host xác thực với DC gần nhất.

- RODC không phù hợp vì cần ghi (domain join, đổi mật khẩu).
- Azure AD DS là domain khác với litware.com.""", ["prereq"])

X(322, """Case Contoso (Seattle). Các storage account ở West US:
- storage1: StorageV2 **Standard**.
- storage2: StorageV2 **Premium**. Premium StorageV2 chỉ dùng page blob, không có Azure Files premium.
- storage3: BlobStorage, không có file share.
- storage4: StorageV1 Premium, chỉ page blob.

Chỉ **storage1** có Azure Files để chứa FSLogix → **storage1**.""", ["storefs", "files"], warn="File gốc chọn A (storage2). Cùng câu này ở Q326 lại chọn D. Azure Files premium cần tài khoản FileStorage, StorageV2 Premium không có file share, nên web chấm theo D (storage1).", ans=["D"])

X(323, """Case Litware: hỏi về hiệu năng.

- Văn phòng Chennai đang **forward DNS qua Boston**, làm tăng độ trễ khi phân giải tên Internet (kể cả endpoint AVD). Cấu hình **DNS resolver ở Chennai dùng DNS của ISP làm forwarder**.
- Đo **round-trip time** tới AVD: **Azure Virtual Desktop Experience Estimator** (công cụ cũ, theo đề).""", ["latency", "netconn"])

X(324, """Case Contoso:

- **Tạo Pool4 (host pool)**: Admin2 (**Desktop Virtualization Contributor**) và Admin4 (**Host Pool Contributor**) đều có quyền tạo host pool. Admin1 (VM Contributor) không có quyền trên AVD. Admin3 (Session Host Operator) chỉ quản lý session host.
- **Join session host vào domain contoso.com**: theo đáp án, **Operator1** (Domain Admins). Admin1–4 là tài khoản **cloud-only**, không có trong AD.""", ["rbac"])

X(325, """Case Contoso, Pool4: pooled, **max session limit 7**, **5 VM**, **depth-first**.

- Số người tối đa = 5 × 7 = **35**.
- 5 phiên đồng thời: depth-first dồn vào một host cho tới khi đủ 7, nên chỉ cần **1** session host.""", ["lb"])

X(326, """Giống Q322: chỉ **storage1** (StorageV2 Standard) có Azure Files.
- StorageV2 Premium và StorageV1 Premium chỉ hỗ trợ page blob.
- BlobStorage không có file share.

→ **storage1.**""", ["storefs", "files"])

X(327, """Case Contoso: VNET4 mới tạo đã peering, nhưng DNS vẫn là Azure DNS mặc định. Session host Pool4 cần join contoso.com, mà tên nội bộ do **DNS trên domain controller** cung cấp. Vì vậy phải đặt **DNS servers của VNET4** trỏ về IP của DC (ví dụ DC trong VNET1).

Address space và peering đã có. Service endpoint và IAM không cần.""", ["dnsvnet"])

X(328, """Case Litware: **cho phép tường minh** lưu lượng giữa session host với Microsoft 365 và hạ tầng AVD, **ít công quản trị**. Có hai cách, mỗi cách là một giải pháp hoàn chỉnh:

- **A**: **Azure Firewall cho mỗi region** (2 instance: East US và South India) quản lý tập trung bằng **Firewall Manager**, dùng FQDN tag WindowsVirtualDesktop/Office365.
- **E**: **NSG + application security groups** với service tag (WindowsVirtualDesktop, AzureCloud…).""", ["fwavd", "nsg", "servicetags"])

X(329, """Case Litware: *"Whenever possible, preinstall agents and apps in the custom virtual machine images."* Nên cài sẵn **FSLogix agent** vào image.

**Không** cài sẵn AVD Agent: agent cần registration token khi cài, và Microsoft khuyến cáo không đưa agent vào image tùy chỉnh. RSAT và MMA không cần.""", ["customimage", "fslogix"])

X(330, """Case Litware: *"Use PowerShell to generate the token used to add the virtual machines as session hosts"*. Vì vậy lệnh đầu tiên là **`New-AzWvdRegistrationInfo`** (tạo registration token cho host pool), sau đó mới tạo VM và cài agent với token.""", ["addhost"])

X(331, """Case Contoso: **Operator2 phải sửa được RDP Properties** của AVD Montreal (thuộc tính của **host pool** Pool1), theo least privilege.

**Desktop Virtualization Host Pool Contributor** có quyền sửa host pool.
- Session Host Operator và User Session Operator không sửa được thuộc tính host pool.
- Desktop Virtualization Contributor quá rộng.""", ["rbac"])

X(332, """Giống Q324:
- **Tạo Pool4**: **Admin2** (Desktop Virtualization Contributor) và **Admin4** (Host Pool Contributor). Muốn tạo cả VM thì cần thêm Virtual Machine Contributor.
- **Join domain**: **Operator1** (Domain Admins).""", ["rbac"], warn="File gốc của câu này chọn \"Admin2 only\", nhưng cùng câu ở Q324 lại chọn \"Admin2 and Admin4 only\". Host Pool Contributor có quyền tạo host pool, nên web chấm theo \"Admin2 and Admin4 only\".")

X(333, """Giống Q321: tạo **AD site** cho mỗi region Azure và triển khai **domain controller** litware.com trên Azure VM trong các site đó. Session host sẽ xác thực với DC gần nhất.

Join Azure AD hay Azure AD DS thay đổi kiến trúc danh tính. RODC không phù hợp.""", ["prereq"])

X(334, """Case Litware: profile Boston lưu trong storage1, dùng AD DS authentication:

1. **Tạo file share và cấu hình quyền share-level.**
2. **Đăng nhập VM1** (đã join domain) bằng **Admin1**: user sync và là local admin. CloudAdmin1 là cloud-only nên không join AD được.
3. **Cài module AzFilesHybrid.**
4. **Chạy `Join-AzStorageAccountForAuth`** để tạo computer account cho storage1 trong AD.""", ["filesad"])

X(335, """Case Litware: Admin1 phải **quản lý workspace** và **xem app nào được gán cho app group**, theo least privilege:

- **Desktop Virtualization Workspace Contributor**: quản lý workspace.
- **Desktop Virtualization Application Group Reader**: xem app group và app trong đó.

Host Pool Contributor, App Group Contributor và User Access Administrator vượt mức cần.""", ["rbac"])

X(336, """Case Litware: **bắt MFA** khi dùng app AVD và **xác thực lại sau 8 giờ**:

- **Cloud apps**: **Azure Virtual Desktop**.
- **Session controls**: **Sign-in frequency** = 8 giờ. Grant = Require MFA.""", ["ca", "califetime"])

X(337, """Case Litware: Admin2 quản lý app group **và publish (gán) app group cho user/group**:

- **Desktop Virtualization Application Group Contributor**: quản lý app group.
- **User Access Administrator**: tạo role assignment (gán *Desktop Virtualization User* cho người dùng). App Group Contributor không có quyền gán role.""", ["rbac"])

X(338, """Case Contoso: **tắt audio output** trong device redirection cho AVD Montreal. Đây là thuộc tính RDP (`audiomode:i:2`) đặt trong **RDP Properties của host pool Pool1**.

Workspace, application group và OU không chứa thuộc tính RDP.""", ["rdp"])

X(339, """Case Contoso: từ Server1, **chuyển User Profile Disks sang FSLogix** bằng script `FSLogix migration` (module *FSLogix.PowerTools*). Script yêu cầu các module **Hyper-V** (mount VHD), **ActiveDirectory** (tra SID user) và **Pester** (kiểm thử của bộ công cụ).

RemoteDesktop và ServerManager không cần.""", ["fslogix"])

X(340, """Case Litware: *"Admin1 uses a local profile only when signing in to the AVD session hosts"* → thêm Admin1 vào nhóm local **FSLogix Profile Exclude List** trên session host. Admin1 sẽ không dùng profile container.

ODFC Exclude chỉ loại Office container. Registry Profiles áp dụng cho mọi người.""", ["fsexclude"])

X(341, """Case Litware: profile Boston phải **replicate đồng bộ giữa hai region Azure**. Storage1 là GPv1 LRS, và kể cả đổi sang GRS thì replication cũng **không đồng bộ**. **FSLogix Cloud Cache** ghi profile đồng thời lên nhiều vị trí (storage ở hai region), đáp ứng yêu cầu đồng bộ và vẫn đảm bảo hiệu năng nhờ cache cục bộ.

ASR dành cho VM.""", ["fscloudcache"])

X(342, """Case Contoso: **"Ensure that the Pool1 virtual machines only run during business hours."** Theo đáp án gốc, dùng **Azure Automation** (runbook/Start-Stop theo lịch) để bật và tắt các VM prefix Pool1.

Auto-shutdown chỉ tắt, không bật lại. Service Health dùng để theo dõi sự cố của Azure. Hiện nay scaling plan là cách được khuyến nghị.""", ["automation", "scaling"])
