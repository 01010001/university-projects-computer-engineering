/*
 * Click nbfs://nbhost/SystemFileSystem/Templates/Licenses/license-default.txt to change this license
 */

package com.mycompany.hafta9;

import java.util.concurrent.Semaphore;

/**
 *
 * @author ahmet
 */


    public class Hafta9 extends Thread { 
int id; 
static Semaphore semaphore = new Semaphore(1); 
public Hafta9(int id) { 
this.id = id; 
} 
@Override
public void run() { 
/*fonksiyon run()*/ 
try { 
semaphore.acquire(); 
/*kritik bölge başlangıcı*/ 
} catch (InterruptedException e) { 
} 
System.out.println("Kritik bolge" + getName()); 
semaphore.release(); 
System.out.println("Thread birakildi:" + getName()); 
} 
public static void main(String[] args) { 
Hafta9 esim1 = new Hafta9(5); 
Hafta9 esim2 = new Hafta9(2); 
esim1.start(); //thread başlat 
esim2.start(); 

}
}
