/*
 * Click nbfs://nbhost/SystemFileSystem/Templates/Licenses/license-default.txt to change this license
 * Click nbfs://nbhost/SystemFileSystem/Templates/Classes/Class.java to edit this template
 */

/**
 *
 * @author ahmet
 */
public class threadexample1 extends Thread {
    // thread'in calismasi icin run() metodu    
@Override
public void run() { 
int a = 10; 
int b = 12; 
int result = a + b; 
System.out.println("Thread calismaya basladi.."); 
System.out.println("iki Sayinin Toplami: " + result); 
} 
public static void main(String args[]) { 
// Thread sınıfını extend eden bir sınıfın ornegini olustur   
threadexample1 t1 = new threadexample1(); 
// start() metodunu cagirarak, run() metodunun calismasini sagla   
t1.start(); 
}
}
