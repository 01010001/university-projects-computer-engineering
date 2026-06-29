/*
 * Click nbfs://nbhost/SystemFileSystem/Templates/Licenses/license-default.txt to change this license
 * Click nbfs://nbhost/SystemFileSystem/Templates/Classes/Class.java to edit this template
 */
import java.io.BufferedReader;
 import java.io.IOException;
 import java.io.InputStreamReader;
 import java.net.Socket;
/**
 *
 * @author ahmet
 */

public class javaclient {
     public static void main(String[] args) {
 try {
     try (Socket socket = new Socket("10.7.224.160", 12345)) {
         BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream()));
         // Sunucudan tarih bilgisini oku
         String date = in.readLine();
         System.out.println("Sunucu tarih bilgisi: " + date);
         // Bağlantıyı kapat
     }
 } catch (IOException e) {
 }
 }
}


