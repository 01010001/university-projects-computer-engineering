/*
 * Click nbfs://nbhost/SystemFileSystem/Templates/Licenses/license-default.txt to change this license
 */

package com.mycompany.labuygulamasi1;

import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import static java.lang.System.out;
import java.net.URL;
import java.net.URLConnection;

/**
 *
 * @author ahmet
 */
public class Labuygulamasi1 {

    public static void main(String[] args) {
        out.println("Hello World!");
        disk();
        eris();
        processKontrol();
        startProcess();
    }
    
    public static void disk(){
        File file = new File("c:"); 
        long totalSpace = file.getTotalSpace(); //toplam boş alan 
        long usableSpace = file.getUsableSpace(); 
        long freeSpace = file.getFreeSpace(); 
 
        out.println(" === Partition Detail ==="); 
 
        out.println(" === bytes ==="); 
        System.out.println("Toplam alan : " + totalSpace + " bytes"); 
        System.out.println("Toplam bos  : " + usableSpace + " bytes"); 
        System.out.println("Bos alan : " + freeSpace + " bytes"); 
 
        System.out.println(" === Megabyte (MB) ==="); 
        System.out.println("MB cinsinden toplam : " + totalSpace / 1024 / 1024 + " mb"); 
        System.out.println("MB cinsinden toplam kullanilabilir : " + usableSpace / 1024 / 1024 + " MB"); 
        System.out.println("MB cinsinden toplam bos : " + freeSpace / 1024 / 1024 + " mb");
    }
    
    public static void eris() { 
        boolean connectivity; 
        try { 
            URL url = new URL("https://bm.subu.edu.tr/"); 
            URLConnection conn = url.openConnection(); 
            conn.connect(); 
            connectivity = true; 
        } catch (IOException e) { 
            connectivity = false; 
        }
        if (connectivity == true) { 
            out.println("baglanti var"); 
        }else{
            out.println("bağlantı başarısız");
        }
    }
    
    public static void processKontrol(){
        try { 
            String line; 
            Process p = 
            Runtime.getRuntime().exec(System.getenv("windir") + "\\system32\\" + "tasklist.exe"); //Windows 
            //Process p = Runtime.getRuntime().exec("ps -e"); //Linux
            try ( 
                    BufferedReader input = new BufferedReader(new 
                    InputStreamReader(p.getInputStream()))) {
                while ((line = input.readLine()) != null) {
                    System.out.println(line); //<-- Parse data here.
                }
            } 
        }catch (IOException err) { 
            err.printStackTrace(); 
        } 
    
    }
    
    
    public static void startProcess(){
       try 
        { 
            String threeCommands[] =  
            { "cmd", "/c",  
                "dir", // prints out directory list text  
                "&&", 
                "ping", "google.com", 
                "&&", 
                "tasklist" // prints out task list text 
            }; 
            
            ProcessBuilder builder = new ProcessBuilder(threeCommands); 
            builder.directory(new File("C://")); 
            builder.redirectErrorStream(); 
            Process subProcess = builder.start(); 
           try ( // this reads from the subprocess's output stream
                   BufferedReader subProcessInputReader = new BufferedReader(new InputStreamReader(subProcess.getInputStream()))) {
               String line = null;
               while ((line = subProcessInputReader.readLine()) != null)
                   System.out.println(line);
           } 
        } 
        catch (IOException e) 
        { 
            e.printStackTrace(); 
        } 
    }
}
    

