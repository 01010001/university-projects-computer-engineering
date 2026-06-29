/*
 * Click nbfs://nbhost/SystemFileSystem/Templates/Licenses/license-default.txt to change this license
 */

package com.mycompany.isletimsistemidersilab3;

import java.io.BufferedReader; 
import java.io.IOException; 
import java.io.InputStream; 
import java.io.InputStreamReader; 

/**
 *
 * @author ahmet
 */
public class Isletimsistemidersilab3 {

    public static void main(String[] args) throws IOException { 
Runtime rt = Runtime.getRuntime(); 
Process dirProc = rt.exec("cmd /C dir"); 
InputStream in = dirProc.getInputStream(); 
try (BufferedReader br = new BufferedReader(new InputStreamReader(in))) { 
String line; 
while ((line = br.readLine()) != null) { 
System.out.println(line); 
} 
} 
} 
}
