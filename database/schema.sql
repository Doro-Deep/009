-- 药店药品库存管理系统数据库建表语句
-- 创建数据库
CREATE DATABASE IF NOT EXISTS pharmacy_management DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE pharmacy_management;

-- 药品分类表
CREATE TABLE IF NOT EXISTS category (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '分类名称',
    description TEXT COMMENT '分类描述',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='药品分类表';

-- 供应商表
CREATE TABLE IF NOT EXISTS supplier (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '供应商名称',
    contact_person VARCHAR(50) COMMENT '联系人',
    phone VARCHAR(20) COMMENT '联系电话',
    address VARCHAR(255) COMMENT '地址',
    email VARCHAR(100) COMMENT '邮箱',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='供应商表';

-- 药品表
CREATE TABLE IF NOT EXISTS medicine (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '药品名称',
    category_id INT COMMENT '分类ID',
    supplier_id INT COMMENT '供应商ID',
    specification VARCHAR(100) COMMENT '规格',
    unit VARCHAR(20) COMMENT '单位',
    purchase_price DECIMAL(10,2) COMMENT '进货价',
    sale_price DECIMAL(10,2) COMMENT '销售价',
    stock_quantity INT DEFAULT 0 COMMENT '库存数量',
    min_stock INT DEFAULT 10 COMMENT '最小库存预警值',
    production_date DATE COMMENT '生产日期',
    expiry_date DATE COMMENT '有效期',
    batch_number VARCHAR(50) COMMENT '批号',
    description TEXT COMMENT '描述',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (category_id) REFERENCES category(id) ON DELETE SET NULL,
    FOREIGN KEY (supplier_id) REFERENCES supplier(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='药品表';

-- 入库记录表
CREATE TABLE IF NOT EXISTS stock_in (
    id INT AUTO_INCREMENT PRIMARY KEY,
    medicine_id INT NOT NULL COMMENT '药品ID',
    supplier_id INT COMMENT '供应商ID',
    quantity INT NOT NULL COMMENT '入库数量',
    purchase_price DECIMAL(10,2) COMMENT '进货价',
    total_price DECIMAL(10,2) COMMENT '总价',
    operator VARCHAR(50) COMMENT '操作人',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    remark TEXT COMMENT '备注',
    FOREIGN KEY (medicine_id) REFERENCES medicine(id),
    FOREIGN KEY (supplier_id) REFERENCES supplier(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='入库记录表';

-- 出库记录表（销售记录）
CREATE TABLE IF NOT EXISTS stock_out (
    id INT AUTO_INCREMENT PRIMARY KEY,
    medicine_id INT NOT NULL COMMENT '药品ID',
    quantity INT NOT NULL COMMENT '出库数量',
    sale_price DECIMAL(10,2) COMMENT '销售价',
    total_price DECIMAL(10,2) COMMENT '总价',
    customer_name VARCHAR(100) COMMENT '客户姓名',
    operator VARCHAR(50) COMMENT '操作人',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    remark TEXT COMMENT '备注',
    FOREIGN KEY (medicine_id) REFERENCES medicine(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='出库记录表';

-- 库存预警表
CREATE TABLE IF NOT EXISTS stock_alert (
    id INT AUTO_INCREMENT PRIMARY KEY,
    medicine_id INT NOT NULL COMMENT '药品ID',
    alert_type ENUM('low_stock', 'expiring') NOT NULL COMMENT '预警类型',
    alert_message VARCHAR(255) NOT NULL COMMENT '预警信息',
    is_read TINYINT(1) DEFAULT 0 COMMENT '是否已读',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (medicine_id) REFERENCES medicine(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='库存预警表';

-- 插入初始数据
-- 插入药品分类
INSERT INTO category (name, description) VALUES 
('感冒药', '用于治疗感冒的药品'),
('退烧药', '用于降低体温的药品'),
('消炎药', '用于消炎的药品'),
('止痛药', '用于缓解疼痛的药品'),
('维生素', '补充维生素的药品');

-- 插入供应商
INSERT INTO supplier (name, contact_person, phone, address, email) VALUES 
('同仁堂药业', '张经理', '13800138001', '北京市海淀区', 'contact@tongrentang.com'),
('云南白药集团', '李经理', '13800138002', '云南省昆明市', 'contact@yunnanbaiyao.com'),
('修正药业', '王经理', '13800138003', '吉林省长春市', 'contact@xiuzheng.com');

-- 插入药品
INSERT INTO medicine (name, category_id, supplier_id, specification, unit, purchase_price, sale_price, stock_quantity, min_stock, production_date, expiry_date, batch_number, description) VALUES 
('感冒灵颗粒', 1, 1, '10g×10袋', '盒', 12.50, 18.00, 50, 10, '2025-01-15', '2027-01-14', '20250115001', '用于感冒引起的头痛、发热、鼻塞、流涕、咽痛等症状'),
('布洛芬缓释胶囊', 2, 2, '0.3g×20粒', '盒', 15.00, 22.00, 30, 5, '2025-02-10', '2027-02-09', '20250210001', '用于缓解轻至中度疼痛如头痛、关节痛、偏头痛、牙痛、肌肉痛、神经痛、痛经'),
('阿莫西林胶囊', 3, 3, '0.25g×24粒', '盒', 8.50, 12.00, 80, 15, '2025-03-05', '2027-03-04', '20250305001', '用于敏感菌所致的感染'),
('维生素C片', 5, 1, '100mg×100片', '瓶', 5.00, 8.00, 100, 20, '2025-01-20', '2028-01-19', '20250120001', '用于预防和治疗坏血病以及各种急、慢性传染性疾病或其他疾病以增强机体抵抗力');
