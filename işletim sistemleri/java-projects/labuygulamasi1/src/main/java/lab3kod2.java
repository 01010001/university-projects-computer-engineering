
import java.io.IOException;

/*
 * Click nbfs://nbhost/SystemFileSystem/Templates/Licenses/license-default.txt to change this license
 * Click nbfs://nbhost/SystemFileSystem/Templates/Classes/Class.java to edit this template
 */

/**
 *
 * @author ahmet
 */
public class lab3kod2 {
    public static void main(String[] args) { 
try { 
// yeni bir process olustur  
System.out.println("Ms Paint programi calistir."); 
Process p = Runtime.getRuntime().exec("mspaint.exe"); 
// siz sonlandırana kadar processi bekler.   
p.waitFor(); 
// Ms Paint.exe programını manuel olarak kapattiginizda buradan devam edecek   
System.out.println("Ms paint programindan ciktiniz."); 
} catch (IOException | InterruptedException ex) { 
System.out.println("exception is:" + ex); 
} 
} 
}
