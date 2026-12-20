"""Lab "Thứ tự & quy trình": procedures to put in order.

Each procedure (PROC) has:
  steps   [(EN text, VI gloss, why, after)]  after = list of step indexes that must come earlier;
          None means "right after the previous step" (strictly linear). Use after to allow
          several correct orders, e.g. capacity pool and AD connection can swap.
  wrong   [(EN text, VI gloss, why it is not part of the procedure)]
  qids    exam questions that drill this procedure (shown as "Câu trong đề")
EN texts follow the wording of the exam answer choices where one exists.
"""

PROCS = []


def PROC(pid, title, topic, qids, goal, steps, wrong, tip=""):
    out = []
    for i, (t, vi, why, after) in enumerate(steps):
        after = ([i - 1] if i else []) if after is None else after
        assert all(0 <= a < i for a in after), (pid, i, after)
        out.append({"t": t, "vi": vi, "why": why, "after": after})
    PROCS.append({"id": pid, "title": title, "topic": topic, "qids": qids, "goal": goal, "steps": out,
                  "wrong": [{"t": t, "vi": vi, "why": why} for t, vi, why in wrong], "tip": tip})


# ---------------------------------------------------------------- images
PROC("gallery-image", "Tạo image trong Azure Compute Gallery", "images", [18, 31],
     "VM1 chạy Windows đã cài sẵn ứng dụng. Bạn cần tạo session host mới từ image của VM1 bằng Azure portal.",
     [("Run Sysprep to generalize VM1 and shut it down.", "Sysprep generalize VM1 rồi tắt máy.",
       "Image dùng cho nhiều VM phải generalized để mỗi VM mới có tên máy và SID riêng.", []),
      ("Create an Azure compute gallery.", "Tạo Azure Compute Gallery.",
       "Gallery là thùng chứa cấp cao nhất. Definition và version đều nằm bên trong gallery.", []),
      ("Create an image definition.", "Tạo image definition.",
       "Definition khai báo OS, generalized/specialized, Gen1/Gen2. Phải có gallery trước.", [1]),
      ("Create an image version.", "Tạo image version từ VM1.",
       "Version là bản image thực sự, được capture từ VM1 đã generalize và lưu vào definition.", [0, 2]),
      ("Deploy the session hosts from the image version.", "Tạo session host từ image version.",
       "Chỉ khi có version mới chọn được nó làm nguồn khi thêm session host.", [3])],
     [("Generate a snapshot of VM1.", "Tạo snapshot VM1.", "Snapshot không phải bước bắt buộc. Image version capture thẳng từ VM."),
      ("Back up VM1.", "Sao lưu VM1.", "Backup để khôi phục VM, không tạo được image."),
      ("Rename the computer with Rename-Computer.", "Đổi tên máy.", "Đổi tên không xóa SID. Phải dùng Sysprep.")],
     "Nhớ thứ bậc gallery → definition → version, giống thư mục → loại → phiên bản.")

PROC("image-update", "Cập nhật ứng dụng trong golden image", "images", [157],
     "Session host đang chạy từ Image1 version 1.1.1 trong Compute Gallery. App1 có bản cập nhật cần đưa vào image.",
     [("From the Azure Compute Gallery, deploy VM1.", "Tạo VM1 từ image version 1.1.1.",
       "Bắt đầu từ chính image đang dùng để giữ nguyên cấu hình cũ.", None),
      ("Perform the update on App1.", "Cập nhật App1 trên VM1.", "Thay đổi phải làm trước khi generalize.", None),
      ("Use Sysprep to generalize VM1.", "Sysprep generalize VM1.",
       "Sau Sysprep không được đăng nhập sửa tiếp. Đây là bước cuối trước khi capture.", None),
      ("Capture VM1 as an image version and store the version in the Azure Compute Gallery.",
       "Capture VM1 thành image version mới (vd 1.1.2) trong gallery.", "Version mới nằm cạnh 1.1.1 trong cùng definition Image1.", None),
      ("Add new session hosts from the new version, then drain and remove the old hosts.",
       "Thêm session host từ version mới, bật drain mode và gỡ host cũ.", "Host cũ không tự cập nhật. Phải thay bằng host mới.", None)],
     [("Capture VM1 as a managed image.", "Capture thành managed image.", "Đề yêu cầu version mới trong Compute Gallery, không phải managed image rời."),
      ("Configure the EndOfLifeDate property for the image.", "Đặt EndOfLifeDate.", "Chỉ là thông tin hết hạn, không tạo bản cập nhật."),
      ("Generate a snapshot of VM1.", "Tạo snapshot VM1.", "Không cần cho quy trình capture.")])

PROC("custom-image-template", "Custom image template (VM Image Builder)", "images", [266, 301, 302],
     "Bạn muốn build image cho Pool1 bằng custom image template của AVD, có sẵn script bật time zone redirection và tắt Storage Sense, ít công nhất.",
     [("Register the Microsoft.VirtualMachineImages resource provider.", "Đăng ký resource provider Microsoft.VirtualMachineImages.",
       "Custom image template chạy trên Azure VM Image Builder. Provider phải được đăng ký trước mọi thứ khác.", []),
      ("Create a user-assigned managed identity and grant it a custom role.", "Tạo user-assigned managed identity và gán custom role.",
       "Image Builder dùng identity này để tạo VM tạm và ghi image vào gallery. Template đòi chọn identity ngay khi tạo.", [0]),
      ("Create an Azure compute gallery.", "Tạo Azure Compute Gallery.", "Nơi lưu image kết quả.", [0]),
      ("Create a VM image definition.", "Tạo VM image definition.", "Đích của template phải là một definition có sẵn.", [2]),
      ("Create a custom image template.", "Tạo custom image template.",
       "Chọn image nguồn, identity, definition đích và các script dựng sẵn (time zone redirection, Disable Storage Sense).", [1, 3]),
      ("Build a custom image.", "Chạy build (Start build).", "Tạo template chưa sinh image. Phải Start build.", [4])],
     [("Create a custom script to build an image template.", "Viết script tự làm.", "Script dựng sẵn đã có, tự viết tốn công hơn."),
      ("Create an Azure Automation account.", "Tạo Automation account.", "Không liên quan tới Image Builder."),
      ("Register the Microsoft.DesktopVirtualization resource provider.", "Đăng ký Microsoft.DesktopVirtualization.", "Provider của AVD đã có từ khi tạo host pool. Image Builder cần provider khác.")])

# ---------------------------------------------------------------- storage
PROC("anf-fslogix", "Azure NetApp Files cho FSLogix", "storage-fslogix", [22, 34, 39, 162],
     "Session host join AD DS. Bạn cần lưu FSLogix profile container trên Azure NetApp Files.",
     [("Register the NetApp Resource Provider.", "Đăng ký resource provider Microsoft.NetApp.", "Subscription phải có provider trước khi tạo bất kỳ tài nguyên ANF nào.", []),
      ("Create a NetApp account.", "Tạo NetApp account.", "Account là tài nguyên cấp cao nhất. Pool và AD connection đều gắn vào account.", [0]),
      ("Delegate a subnet to Microsoft.NetApp/volumes.", "Delegate một subnet cho Microsoft.NetApp/volumes.",
       "Volume cần subnet được delegate. Bước này độc lập với account nên làm lúc nào cũng được, miễn trước khi tạo volume.", []),
      ("Create a capacity pool.", "Tạo capacity pool.", "Chọn service level và dung lượng. Pool nằm trong account.", [1]),
      ("Configure an Active Directory connection.", "Cấu hình Active Directory connection.",
       "Volume SMB phải join AD DS. AD connection gắn với account, nên có thể làm trước hoặc sau capacity pool.", [1]),
      ("Create an SMB volume.", "Tạo volume SMB.", "Volume cần đủ pool, AD connection và subnet delegate.", [2, 3, 4]),
      ("Point FSLogix VHDLocations on the session hosts to the volume path.", "Đặt VHDLocations của FSLogix trỏ tới đường dẫn volume.", "Cuối cùng mới cấu hình client dùng share.", [5])],
     [("Create a new NFS volume.", "Tạo volume NFS.", "FSLogix dùng SMB, không dùng NFS."),
      ("Create an Azure file share.", "Tạo Azure file share.", "Đó là Azure Files, không phải Azure NetApp Files."),
      ("Create an Azure File Sync Storage Sync Service.", "Tạo Storage Sync Service.", "File Sync đồng bộ file server, không liên quan."),
      ("Create and assign a managed identity.", "Tạo managed identity.", "ANF không cần managed identity cho volume SMB.")],
     "Đề thường ghi 'More than one order is correct': capacity pool và AD connection đổi chỗ được, nhưng account luôn trước và volume luôn sau.")

PROC("anf-snapshot", "Snapshot policy cho volume ANF", "storage-fslogix", [195],
     "Profile FSLogix đã nằm trên volume Azure NetApp Files. Bạn cần sao lưu định kỳ bằng snapshot.",
     [("Register the Azure NetApp snapshot policy feature.", "Đăng ký tính năng snapshot policy.", "Tính năng phải được bật cho subscription trước khi tạo policy.", None),
      ("Create a snapshot policy.", "Tạo snapshot policy (hourly/daily/weekly/monthly).", "Policy nằm trong NetApp account.", None),
      ("Apply a snapshot policy to a volume.", "Gán snapshot policy cho volume.", "Policy chỉ chạy khi đã gán vào volume.", None)],
     [("Create an Azure NetApp account.", "Tạo NetApp account.", "Account đã có sẵn vì volume đang chạy."),
      ("Register the NetApp Resource Provider.", "Đăng ký NetApp Resource Provider.", "Provider đã đăng ký từ khi tạo ANF."),
      ("Create a Recovery Services vault.", "Tạo Recovery Services vault.", "Snapshot ANF không dùng vault.")])

PROC("files-adds", "Azure Files với AD DS cho FSLogix", "storage-fslogix", [334],
     "Session host join AD DS on-premises (đồng bộ với Entra ID). Profile lưu trên Azure Files, xác thực SMB bằng AD DS.",
     [("Create a file share and configure share permissions.", "Tạo file share.", "Cần storage account và share trước khi join chúng vào AD.", []),
      ("Sign in to a domain-joined VM with a synced admin account.", "Đăng nhập VM đã join domain bằng tài khoản admin đồng bộ (hybrid).",
       "Lệnh join phải chạy trên máy join domain, bằng tài khoản vừa có quyền trong AD DS vừa có quyền trên storage account. Tài khoản cloud-only không làm được.", []),
      ("Install the AzFilesHybrid PowerShell module.", "Cài module AzFilesHybrid.", "Module chứa lệnh Join-AzStorageAccountForAuth.", [1]),
      ("Run the Join-AzStorageAccountForAuth cmdlet.", "Chạy Join-AzStorageAccountForAuth.", "Tạo computer account cho storage account trong AD DS và bật AD DS auth.", [0, 2]),
      ("Assign the Storage File Data SMB Share Contributor role to users.", "Gán role Storage File Data SMB Share Contributor cho người dùng.", "Quyền cấp share để người dùng đọc ghi profile.", [3]),
      ("Configure NTFS permissions on the share.", "Cấu hình quyền NTFS.", "Quyền thư mục, giúp mỗi người chỉ thấy profile của mình.", [3]),
      ("Set the FSLogix registry keys (Enabled, VHDLocations) on the session hosts.", "Đặt registry FSLogix trên session host.", "Client dùng share sau khi quyền đã xong.", [4, 5])],
     [("Sign in to the VM with a cloud-only account.", "Đăng nhập bằng tài khoản cloud-only.", "Tài khoản cloud-only không có trong AD DS nên không tạo được computer account."),
      ("Enable Microsoft Entra Kerberos for the storage account.", "Bật Entra Kerberos.", "Đó là phương án cho session host Entra-joined, không phải AD DS."),
      ("Create a blob container.", "Tạo blob container.", "FSLogix cần SMB file share.")])

PROC("files-entra-kerberos", "Azure Files với Microsoft Entra Kerberos", "storage-fslogix", [160],
     "Người dùng hybrid, session host Microsoft Entra joined. Profile phải trên SSD độ trễ thấp và xác thực SMB.",
     [("Create a Premium file shares storage account.", "Tạo storage account Premium file shares.", "Premium = SSD, độ trễ thấp.", []),
      ("Enable Microsoft Entra Kerberos authentication.", "Bật Microsoft Entra Kerberos cho storage account.", "Host Entra-joined lấy Kerberos ticket từ Entra ID để vào share.", [0]),
      ("Create a file share.", "Tạo file share.", "Share có thể tạo bất kỳ lúc nào sau khi có account. Đề đặt nó sau bước bật Kerberos.", [0]),
      ("Grant admin consent to the storage account's Microsoft Entra application.", "Cấp admin consent cho app của storage account.", "Bật Entra Kerberos sinh một app registration cần admin consent.", [1]),
      ("Assign the Storage File Data SMB Share Contributor role to users.", "Gán role SMB Share Contributor.", "Quyền cấp share cho người dùng.", [2]),
      ("Configure NTFS permissions on the share.", "Cấu hình quyền NTFS.", "Quyền thư mục cho profile.", [1, 2]),
      ("Enable Kerberos ticket retrieval on the session hosts and set FSLogix VHDLocations.", "Trên session host bật CloudKerberosTicketRetrievalEnabled và đặt VHDLocations.",
       "Client phải được bật lấy ticket Kerberos từ Entra ID thì mới mount được share.", [2, 3])],
     [("Create a Premium page blobs storage account.", "Tạo account Premium page blobs.", "Page blob không có SMB share."),
      ("Create a blob container.", "Tạo blob container.", "FSLogix cần SMB file share."),
      ("Configure an Azure Storage connection string.", "Cấu hình connection string.", "Connection string là cho Cloud Cache trên blob, không dùng ở đây."),
      ("Run the Join-AzStorageAccountForAuth cmdlet.", "Chạy Join-AzStorageAccountForAuth.", "Đó là AD DS auth, cần máy join domain.")])

PROC("files-entrads", "Azure Files với Microsoft Entra Domain Services", "storage-fslogix", [288],
     "Session host join managed domain Microsoft Entra Domain Services. Profile FSLogix lưu trên share1.",
     [("Create a storage account and an Azure Files share.", "Tạo storage account và share.", "Nơi chứa profile.", None),
      ("Enable the Microsoft Entra Domain Services identity source for share1.", "Bật identity source Microsoft Entra Domain Services.", "Chọn đúng nguồn danh tính khớp với nơi host join.", None),
      ("Assign the Storage File Data SMB Share Contributor role to users and grant permissions.", "Gán role SMB Share Contributor và cấp quyền.", "Contributor cho đọc ghi. Reader không đủ.", None),
      ("Configure NTFS permissions on the share.", "Cấu hình quyền NTFS.", "Quyền thư mục, cần identity source đã bật.", [1]),
      ("Set registry keys on the session hosts to use Profile Containers.", "Đặt registry FSLogix trên host.", "Cuối cùng cấu hình client.", [2, 3])],
     [("Assign the Storage File Data SMB Share Reader role to users and grant permissions.", "Gán role SMB Share Reader.", "Reader chỉ đọc, profile cần ghi."),
      ("Enable the Microsoft Entra Kerberos identity source for share1.", "Bật Entra Kerberos.", "Host join Entra Domain Services, không phải Entra joined."),
      ("Run the Join-AzStorageAccountForAuth cmdlet.", "Chạy Join-AzStorageAccountForAuth.", "Lệnh này cho AD DS on-premises.")])

PROC("temp-disk-d", "Trả ổ D: cho đĩa dữ liệu mới", "vm-sizing", [30],
     "Ổ D: của Host1 là Temporary Storage chứa page file. Ứng dụng mới phải cài trên ổ D 500 GB, vẫn giữ hiệu năng.",
     [("Move the page file to drive C.", "Chuyển page file sang ổ C (tạm thời).", "Page file đang khóa ổ D:, phải chuyển đi rồi khởi động lại.", None),
      ("Change the drive letter of Temporary Storage (D:).", "Đổi chữ ổ của Temporary Storage (vd thành T:).", "Giải phóng chữ D.", None),
      ("Add the new disk and assign drive D.", "Thêm đĩa mới và gán chữ D.", "Chữ D đã trống.", None),
      ("Move the page file to Temporary Storage.", "Chuyển page file về Temporary Storage.", "Page file trên đĩa tạm SSD cục bộ giữ hiệu năng như cũ.", None)],
     [("Mark Temporary Storage (D:) as Active.", "Đánh dấu ổ tạm là Active.", "Active dùng cho phân vùng khởi động, không liên quan."),
      ("Move the page file to System Reserved.", "Chuyển page file sang System Reserved.", "Phân vùng System Reserved quá nhỏ và không dùng cho page file.")])

# ---------------------------------------------------------------- apps
PROC("msix-app-attach", "Đưa ứng dụng vào MSIX app attach", "apps", [136, 175],
     "Bạn có App1 dạng MSI và muốn phát hành cho Pool1 bằng MSIX app attach.",
     [("Generate a signing certificate.", "Tạo chứng chỉ ký (code signing).", "Gói MSIX bắt buộc được ký.", []),
      ("Use the MSIX Packaging Tool to convert App1 into an MSIX package.", "Dùng MSIX Packaging Tool chuyển App1 thành gói MSIX và ký.", "Cần chứng chỉ để ký gói.", [0]),
      ("Run msixmgr.exe to convert the MSIX package into a VHDX file.", "Chạy msixmgr.exe giải nén gói MSIX vào image VHDX/CIM.", "App attach mount image, không mount trực tiếp file .msix.", [1]),
      ("Store the VHDX file in Azure Files.", "Lưu image VHDX trên Azure Files.", "Session host đọc image qua SMB share.", [2]),
      ("Install the signing certificate on the session hosts.", "Cài chứng chỉ ký vào session host (Trusted People).", "Host phải tin chứng chỉ thì mới chạy gói. Làm lúc nào cũng được sau khi có chứng chỉ.", [0]),
      ("Add the MSIX package to a host pool.", "Thêm package vào host pool.", "Trỏ tới image trên share.", [3]),
      ("Assign the app to users and publish it.", "Gán ứng dụng cho người dùng và publish.", "Bước cuối khi package đã có trong pool.", [4, 5])],
     [("Generate an encryption certificate.", "Tạo chứng chỉ mã hóa.", "MSIX cần chứng chỉ ký, không phải mã hóa."),
      ("Store the MSIX package in Azure Files.", "Lưu file .msix lên share.", "Phải lưu image VHDX/CIM, không phải file gói."),
      ("Use the Convert-VHD PowerShell cmdlet to convert App1 into a VHDX file.", "Dùng Convert-VHD.", "Convert-VHD chỉ đổi định dạng đĩa, không tạo image app attach.")],
     "Thứ tự nhớ nhanh: ký → đóng gói → giải nén vào image → lên share → thêm vào pool.")

# ---------------------------------------------------------------- host pools / identity
PROC("add-existing-vm", "Thêm VM có sẵn vào host pool", "host-pools", [8, 278],
     "Host3 là VM Windows 11 đã tạo sẵn. Bạn cần thêm nó làm session host thứ ba của Pool1.",
     [("Join Host3 to the same domain (or Microsoft Entra ID) as the other session hosts.", "Join Host3 vào cùng domain/Entra ID với các host khác.", "Session host phải dùng cùng kiểu danh tính để người dùng đăng nhập được.", []),
      ("Generate a registration key.", "Tạo registration key cho Pool1.", "Agent cần key này để đăng ký vào đúng host pool. Key có hạn tối đa 27 ngày.", []),
      ("Install the Azure Virtual Desktop Agent and enter the registration key.", "Cài Azure Virtual Desktop Agent, nhập registration key.", "Cần cả máy đã join và key.", [0, 1]),
      ("Install the Azure Virtual Desktop Agent Boot Loader.", "Cài Agent Boot Loader.", "Boot Loader cài sau agent.", [2]),
      ("Check that Host3 shows as Available in Pool1.", "Kiểm tra Host3 ở trạng thái Available.", "Xác nhận đăng ký thành công.", [3])],
     [("Register the Microsoft.DesktopVirtualization provider.", "Đăng ký provider Microsoft.DesktopVirtualization.", "Đã có từ khi tạo Pool1."),
      ("Assign a scaling plan to Pool1.", "Gán scaling plan.", "Không cần để thêm host."),
      ("Generate a certificate for Host3.", "Tạo chứng chỉ cho Host3.", "Agent dùng registration key, không dùng chứng chỉ."),
      ("Deallocate the existing session hosts.", "Deallocate các host cũ.", "Không ảnh hưởng tới việc thêm host mới.")])

PROC("entra-ds-hosts", "Session host join Microsoft Entra Domain Services", "identity", [2, 40],
     "Tenant cloud-only. Bạn triển khai managed domain vào VNET1 rồi muốn session host join domain đó bằng tài khoản Admin1.",
     [("Deploy a Microsoft Entra Domain Services managed domain to VNET1.", "Triển khai managed domain vào VNET1.", "Mọi bước khác phụ thuộc vào domain.", []),
      ("Modify the DNS settings of VNET1.", "Đổi DNS server của VNET1 thành IP của domain controller.", "Không có bước này VM không phân giải được tên domain nên join thất bại.", [0]),
      ("Add Admin1 to the AAD DC Administrators group.", "Thêm Admin1 vào nhóm AAD DC Administrators.", "Tài khoản join máy cần quyền trong managed domain.", [0]),
      ("Change the password of cloud-only users, including Admin1.", "Người dùng cloud-only đổi mật khẩu.", "Đổi mật khẩu để Entra ID sinh password hash đồng bộ xuống managed domain.", [0]),
      ("Deploy the session hosts and join them to the managed domain by using Admin1.", "Tạo session host, join domain bằng Admin1.", "Cần DNS đúng và Admin1 đủ quyền, có hash mật khẩu.", [1, 2, 3])],
     [("Add a custom domain name to the tenant.", "Thêm custom domain cho tenant.", "Không cần để join managed domain."),
      ("Implement Azure AD Connect cloud sync.", "Triển khai cloud sync.", "Tenant cloud-only, không có AD on-premises để đồng bộ."),
      ("Assign the Cloud device administrator role to Admin1.", "Gán role Cloud device administrator.", "Role này quản thiết bị Entra, không cho quyền join managed domain.")])

PROC("bicep-deploy", "Triển khai AVD bằng Bicep với Azure CLI", "host-pools", [298],
     "Bạn có file AVD.bicep và muốn triển khai bằng Azure CLI.",
     [("az bicep build", "Biên dịch Bicep sang ARM JSON.", "Không bắt buộc vì CLI tự biên dịch, nhưng đề đặt nó ở bước 1.", []),
      ("az group create", "Tạo resource group.", "Nơi chứa tài nguyên triển khai. Có thể tạo trước hoặc sau khi build.", []),
      ("az deployment group create", "Triển khai template vào resource group.", "Cần resource group đã có.", [0, 1])],
     [("az bicep publish", "Đẩy module lên registry.", "Dùng để chia sẻ module, không triển khai."),
      ("az desktopvirtualization hostpool create", "Tạo host pool trực tiếp.", "Bỏ qua file Bicep."),
      ("az bicep install", "Cài Bicep CLI.", "CLI tự cài khi cần.")])

# ---------------------------------------------------------------- network / security
PROC("bastion-native", "Dùng mstsc qua Azure Bastion native client", "network", [82],
     "Host1 không có public IP. Bạn muốn dùng mstsc.exe trên Device1 (có Azure CLI) để vào Host1 qua Bastion1 (đang Basic SKU).",
     [("Change Bastion1 to the Standard SKU.", "Nâng Bastion1 lên Standard.", "Basic không hỗ trợ native client.", None),
      ("On Bastion1, select Native Client Support.", "Bật Native Client Support.", "Tùy chọn này chỉ có ở Standard trở lên.", None),
      ("On Device1, run the az network bastion rdp command.", "Chạy az network bastion rdp trên Device1.", "Lệnh mở mstsc qua tunnel của Bastion.", None)],
     [("On Bastion1, enable Kerberos authentication.", "Bật Kerberos trên Bastion.", "Không cần để dùng native client."),
      ("On Host1, enable just-in-time (JIT) VM access.", "Bật JIT cho Host1.", "JIT mở cổng qua NSG, không liên quan Bastion."),
      ("Assign a public IP address to Host1.", "Gán public IP cho Host1.", "Bastion chính là để khỏi cần public IP.")])

# ---------------------------------------------------------------- monitor / BCDR
PROC("backup-move-vault", "Chuyển backup Azure Files sang vault khác", "monitor-bcdr", [120],
     "share1 đang backup vào Vault1. Bạn cần backup share1 vào Vault2.",
     [("Stop the backup for share1.", "Dừng backup share1 trên Vault1.", "Phải dừng bảo vệ trước khi gỡ đăng ký.", None),
      ("Unregister storage1.", "Gỡ đăng ký storage1 khỏi Vault1.", "Một storage account chỉ đăng ký với một vault.", None),
      ("Configure share1 to back up to Vault2.", "Cấu hình backup share1 vào Vault2.", "Storage1 đã tự do để đăng ký với Vault2.", None)],
     [("Delete the share1 snapshots.", "Xóa snapshot của share1.", "Không bắt buộc. Dừng backup có thể giữ hoặc xóa dữ liệu."),
      ("Disable soft delete for share1.", "Tắt soft delete.", "Không liên quan việc đổi vault.")])

PROC("files-backup", "Backup Azure file share bằng Azure Backup", "monitor-bcdr", [258],
     "Profile FSLogix nằm trên share1. Bạn cần sao lưu share1 bằng Azure Backup.",
     [("Create a Recovery Services vault.", "Tạo Recovery Services vault (cùng region).", "Azure Files backup dùng Recovery Services vault.", None),
      ("Configure backup: select storage1 and share1.", "Cấu hình backup: chọn storage1 và share1.", "Bước này đăng ký storage account với vault.", None),
      ("Choose or create a backup policy and enable backup.", "Chọn backup policy và bật backup.", "Policy quy định lịch và thời gian giữ.", None)],
     [("Create an Azure Backup vault.", "Tạo Backup vault.", "Backup vault dùng cho disk/blob, không dùng cho Azure Files."),
      ("Create a new Azure Storage account.", "Tạo storage account mới.", "Storage account đã có.")])

PROC("disk-backup", "Backup data disk của session host", "monitor-bcdr", [218],
     "Host pool personal, mỗi host có OS disk và data disk. Bạn cần backup riêng data disk.",
     [("Create a backup vault.", "Tạo Backup vault.", "Azure Disk Backup dùng Backup vault.", None),
      ("Create a backup policy and configure a backup.", "Tạo backup policy và cấu hình backup.", "Chọn disk cần bảo vệ.", None),
      ("Grant permissions for the vault.", "Cấp quyền cho managed identity của vault.", "Disk Backup Reader trên disk và Disk Snapshot Contributor trên resource group snapshot. Portal báo thiếu quyền ở bước validate.", None)],
     [("Create a Recovery Services vault.", "Tạo Recovery Services vault.", "Recovery Services vault backup cả VM, không backup riêng disk."),
      ("Configure a managed identity.", "Cấu hình managed identity riêng.", "Vault đã có system-assigned identity sẵn.")])

PROC("asr-failover", "Chuẩn bị failover host pool sang region khác", "monitor-bcdr", [198],
     "Host pool ở US East. Bạn cần session host failover được sang US West bằng Azure Site Recovery.",
     [("Create a Recovery Services vault.", "Tạo Recovery Services vault ở region đích.", "Site Recovery hoạt động trong Recovery Services vault.", None),
      ("Enable replication for the session hosts.", "Bật replication cho session host.", "Chọn VM nguồn và region đích.", None),
      ("Create a recovery plan.", "Tạo recovery plan.", "Gom các VM để failover cùng lúc theo thứ tự.", None),
      ("Run a test failover.", "Chạy test failover.", "Kiểm tra mà không ảnh hưởng production.", None)],
     [("Create a virtual machine snapshot of each session host.", "Snapshot từng host.", "Snapshot nằm cùng region, không cho failover."),
      ("Create an Azure Storage account that uses geo-redundant storage (GRS).", "Tạo storage GRS.", "GRS sao chép dữ liệu, không failover VM.")])

PROC("migrate-lakeside", "Đánh giá RDS bằng Azure Migrate và Lakeside", "monitor-bcdr", [245],
     "Case Contoso: cần đánh giá deployment RDS ở Seattle (VM có prefix Pool2) dựa trên mức sử dụng thực tế.",
     [("Create a project in Azure Migrate.", "Tạo project trong Azure Migrate.", "Mọi công cụ đánh giá đăng ký vào project.", None),
      ("Register the Lakeside tool with Azure Migrate.", "Đăng ký công cụ Lakeside với project.", "Lakeside SysTrack là công cụ đánh giá VDI.", None),
      ("Install agents on the virtual machines that have the Pool2 prefix.", "Cài agent trên các VM Pool2.", "Agent thu dữ liệu sử dụng của RDS Seattle.", None)],
     [("Install agents on the virtual machines that have the Pool3 prefix.", "Cài agent trên VM Pool3.", "Pool3 không phải RDS Seattle."),
      ("Add the Azure Advisor recommendation digest.", "Thêm Advisor digest.", "Advisor không đánh giá RDS on-premises."),
      ("Create a Recovery Service vault.", "Tạo Recovery Services vault.", "Không liên quan đánh giá.")])
