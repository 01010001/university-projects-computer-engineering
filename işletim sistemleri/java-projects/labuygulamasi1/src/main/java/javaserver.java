/*
 * Click nbfs://nbhost/SystemFileSystem/Templates/Licenses/license-default.txt to change this license
 * Click nbfs://nbhost/SystemFileSystem/Templates/Classes/Class.java to edit this template
 */
 import java.io.IOException;
 import java.io.PrintWriter;
 import java.net.ServerSocket;
 import java.net.Socket;
 import java.text.SimpleDateFormat;
 import java.util.Date;
/**
 *
 * @author ahmet
 */
public class javaserver {
     public static void main(String[] args) {
 try {
 ServerSocket serverSocket = new ServerSocket(12345);
 System.out.println("Sunucu başlatıldı. Bağlantı bekleniyor...");
 while (true) {
     try (Socket clientSocket = serverSocket.accept()) {
         System.out.println("Bir istemci bağlandı.");
         PrintWriter out = new PrintWriter(clientSocket.getOutputStream(), true);
         // Tarih ve saat bilgisini al
         SimpleDateFormat dateFormat = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
         String date = dateFormat.format(new Date());
         // İstemciye tarih bilgisini gönder
         out.println(date);
         // Bağlantıyı kapat
     }
 }
 } catch (IOException e) {
 }
 }
}
