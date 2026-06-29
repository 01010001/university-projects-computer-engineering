/*
 * PROJE 13, PROJE 13, PROJE 13, PROJE 13, PROJE 13, PROJE 13, PROJE 13
 */



package com.mycompany.objectlocation;

import java.lang.reflect.Field;
import sun.misc.Unsafe;

/**
 *
 * @author ahmet
 */
public class Objectlocation {

    private static int apple = 10;
    private int orange = 10;

    public static void main(String[] args) throws Exception {
        Unsafe unsafe = getUnsafeInstance();
        Field appleField = Objectlocation.class.getDeclaredField("apple");
        System.out.println("Location of Apple: "
                + unsafe.staticFieldOffset(appleField));
        Field orangeField = Objectlocation.class.getDeclaredField("orange");
        System.out.println("Location of Orange: "
                + unsafe.objectFieldOffset(orangeField));
    }

    private static Unsafe getUnsafeInstance() throws SecurityException,
            NoSuchFieldException, IllegalArgumentException,
            IllegalAccessException {
        Field theUnsafeInstance = Unsafe.class.getDeclaredField("theUnsafe");
        theUnsafeInstance.setAccessible(true);
        return (Unsafe) theUnsafeInstance.get(Unsafe.class);
    }
}
