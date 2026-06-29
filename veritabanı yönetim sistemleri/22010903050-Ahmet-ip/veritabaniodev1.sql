CREATE DATABASE VERITABANIODEV;
USE VERITABANIODEV;

CREATE TABLE seçimler(
--primary key not null içerirmiþ
    secim_id INT PRIMARY KEY IDENTITY,
    secim_tarihi DATE NOT NULL
);

--seçim bölgeleri ilçe olarak düþünülebilir bir üstünde il var
CREATE TABLE secim_bolgeleri (
    bolge_id INT PRIMARY KEY IDENTITY,
    bolge_adi NVARCHAR(100) NOT NULL,
    sehir_adi NVARCHAR(100) NOT NULL,
    nufus_mevcudu INT NOT NULL
);

CREATE TABLE partiler(
    parti_id INT PRIMARY KEY IDENTITY,
	
    parti_adi NVARCHAR(100) NOT NULL,
    parti_baskani NVARCHAR(100) NOT NULL,
);


CREATE TABLE sandiklar (
    -- bütün sandýklarýn numarasinin birbirinden farklý olduðu kabul edildi
    sandik_no INT PRIMARY KEY,
    bolge_id INT,
    FOREIGN KEY (bolge_id) REFERENCES secim_bolgeleri(bolge_id)
);


CREATE TABLE secmenler(
    kimlik_numarasi INT PRIMARY KEY,
--türkiyedeki en uzun isim: Aybike Güliz Enzel Yaðmur Eflinnisa Nebioðullarý
    adi NVARCHAR(50) NOT NULL,
    soyadi NVARCHAR(50) NOT NULL,
    ikametgah NVARCHAR(255),
    bolge_id INT,
    sandik_no INT,
    FOREIGN KEY (bolge_id) REFERENCES secim_bolgeleri(bolge_id),
    FOREIGN KEY (sandik_no) REFERENCES sandiklar(sandik_no)
);

CREATE TABLE adaylar (
    aday_kimlik_numarasi INT PRIMARY KEY,
    adi NVARCHAR(50) NOT NULL,
    soyadi NVARCHAR(50) NOT NULL,
    parti_id INT,
    FOREIGN KEY (parti_id) REFERENCES partiler(parti_id),
    secim_id INT,
    FOREIGN KEY (secim_id) REFERENCES seçimler(secim_id)
);


CREATE TABLE oylar (
    oy_id INT PRIMARY KEY IDENTITY,
    kimlik_numarasi INT,
    FOREIGN KEY (kimlik_numarasi) REFERENCES secmenler(kimlik_numarasi),
    aday_kimlik_numarasi INT,
    FOREIGN KEY (aday_kimlik_numarasi) REFERENCES adaylar(aday_kimlik_numarasi),
    secim_id INT,
    FOREIGN KEY (secim_id) REFERENCES seçimler(secim_id),
    sandik_no INT,
    FOREIGN KEY (sandik_no) REFERENCES sandiklar(sandik_no)
);
