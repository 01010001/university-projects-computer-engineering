
import java.io.IOException;

/*
 * Click nbfs://nbhost/SystemFileSystem/Templates/Licenses/license-default.txt to change this license
 * Click nbfs://nbhost/SystemFileSystem/Templates/Classes/Class.java to edit this template
 */

/**
 *
 * @author ahmet
 */
public class lab3kod4 {
    public static void main(String[] args) { 
try { 
System.out.println("Ms paint ve Notepad birlikte calistir.\n"); 
System.out.println("1. Ms Paint calisacak."); 
Process p1 = Runtime.getRuntime().exec("mspaint.exe"); 
System.out.println("2. Notepad calisacak.\n\n"); 
Process p2 = Runtime.getRuntime().exec("notepad.exe"); 
// p1 processinin bitmesi beklenecek.   
p1.waitFor(); 
// MS Paint uygulaması bittiginde buradan devam edecek   
System.out.println("Ms-paint programindan ciktiniz."); 
p2.waitFor(); 
System.out.println("Notepad programindan ciktiniz."); 
} catch (IOException | InterruptedException ex) { 
System.out.println("Oops! Bir hata olustu."); 
} 
} 
}
