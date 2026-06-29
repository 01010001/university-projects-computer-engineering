/*
 * Click nbfs://nbhost/SystemFileSystem/Templates/Licenses/license-default.txt to change this license
 * Click nbfs://nbhost/SystemFileSystem/Templates/Classes/Class.java to edit this template
 */
package com.mycompany.labuygulamasi1.internetkontrolveparametrecalistirma;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.URL;
import java.net.URLConnection;

/**
 *
 * @author ahmet
 */
public class internetbaglantikontrolu {
    
    public static void main(String[] args) throws IOException{
        if (args.length != 3) {
            System.err.println("Usage: java OSProcess <command>");
            System.exit(0);
        }
        
        ProcessBuilder pb = new ProcessBuilder(args[0], args[1], args[2], "www.subu.edu.tr");        
        
        Process process = pb.start();
        
        InputStream is = process.getInputStream();
        
        InputStreamReader isr = new InputStreamReader(is);
        
        try (BufferedReader br = new BufferedReader(isr)) {
            String line;
            while((line = br.readLine()) != null){
                System.out.println(line);
            }
        }
        
        String[] commandLine = {args[0], args[1], "dir"};
        
        Process process2 = Runtime.getRuntime().exec(commandLine);
        
        //process id
        System.out.println(process2.pid());
        
        eris();   
    }
    
    public static void eris(){
        boolean connectivity;
        try {
            URL url = new URL("https://www.subu.edu.tr");
            URLConnection conn = url.openConnection();
            conn.connect();
            connectivity = true;
        } catch (IOException e) {
            connectivity = false;
        }
        
        if (connectivity == true) {
            System.out.println("Baglanti Basarili!");
        }
    }
    
}
